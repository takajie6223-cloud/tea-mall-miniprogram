"""订单：预览→创建→支付→(模拟)发货→物流轨迹→确认收货。支付不走真微信，直接置已付。"""

import json
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException

from ..db import conn, new_id, rows
from ..security import current_user
from ..services import logistics

router = APIRouter(prefix="/api/orders")

FREE_FREIGHT = 99.0
FREIGHT = 12.0

STATUS_TEXT = {"pending": "待付款", "paid": "待发货", "shipped": "待收货",
               "completed": "已完成", "cancelled": "已关闭"}


def _pick_items(db, uid: str, body) -> list[dict]:
    """从购物车勾选行 或 直接购买(goods_id+spec_id+qty) 取出待购明细。"""
    out = []
    if body.get("source") == "direct":
        g = db.execute("SELECT g.name, g.image, g.stock, s.id AS spec_id, s.name AS spec_name, s.price, s.stock AS spec_stock "
                       "FROM goods g JOIN goods_specs s ON s.goods_id=g.id "
                       "WHERE g.id=? AND s.id=?",
                       (body.get("goods_id"), body.get("spec_id"))).fetchone()
        if not g:
            raise HTTPException(404, "茶品或规格不存在")
        qty = max(1, int(body.get("qty", 1)))
        if g["stock"] < qty or g["spec_stock"] < qty:
            raise HTTPException(400, f"「{g['name']}」库存不足")
        out.append({"goods_id": body["goods_id"], "spec_id": g["spec_id"],
                    "name": g["name"], "spec_name": g["spec_name"], "image": g["image"],
                    "price": g["price"], "qty": qty})
    else:
        ids = body.get("item_ids") or []
        if not ids:
            raise HTTPException(400, "购物车里没有选中的茶品")
        marks = ",".join("?" * len(ids))
        for r in db.execute(
                f"SELECT c.id, c.goods_id, c.spec_id, c.qty, g.name, g.image, s.name AS spec_name, s.price, s.stock "
                f"FROM cart_items c JOIN goods g ON g.id=c.goods_id JOIN goods_specs s ON s.id=c.spec_id "
                f"WHERE c.user_id=? AND c.id IN ({marks})", [uid, *ids]):
            if r["qty"] > r["stock"]:
                raise HTTPException(400, f"「{r['name']}」库存不足")
            out.append({"cart_id": r["id"], "goods_id": r["goods_id"], "spec_id": r["spec_id"],
                        "name": r["name"], "spec_name": r["spec_name"], "image": r["image"],
                        "price": r["price"], "qty": r["qty"]})
    if not out:
        raise HTTPException(400, "没有有效的结算商品")
    return out


def _coupon_discount(db, uid: str, user_coupon_id: str, subtotal: float):
    if not user_coupon_id:
        return 0.0, ""
    uc = db.execute(
        "SELECT uc.*, c.title, c.threshold, c.discount, c.valid_days, "
        "datetime(uc.created_at, '+' || c.valid_days || ' days') AS expire_at "
        "FROM user_coupons uc JOIN coupons c ON c.id=uc.coupon_id "
        "WHERE uc.id=? AND uc.user_id=?", (user_coupon_id, uid)).fetchone()
    if not uc:
        raise HTTPException(404, "优惠券不存在")
    if uc["status"] != "unused":
        raise HTTPException(400, "优惠券已使用")
    if datetime.now() > datetime.strptime(uc["expire_at"], "%Y-%m-%d %H:%M:%S"):
        raise HTTPException(400, "优惠券已过期")
    if subtotal < uc["threshold"]:
        raise HTTPException(400, f"满 {uc['threshold']:.0f} 元可用该券")
    return min(uc["discount"], subtotal), uc["title"]


def _amounts(items, discount):
    goods = sum(i["price"] * i["qty"] for i in items)
    freight = 0.0 if goods - discount >= FREE_FREIGHT or goods >= FREE_FREIGHT else FREIGHT
    pay = max(round(goods - discount + freight, 2), 0.01)
    return round(goods, 2), freight, discount, pay


@router.post("/preview")
def preview(body: dict, uid: str = Depends(current_user)):
    db = conn()
    items = _pick_items(db, uid, body)
    discount, title = _coupon_discount(db, uid, body.get("user_coupon_id"), 
                                       sum(i["price"] * i["qty"] for i in items))
    goods, freight, discount, pay = _amounts(items, discount)
    addr = db.execute("SELECT * FROM addresses WHERE user_id=? ORDER BY is_default DESC LIMIT 1",
                      (uid,)).fetchone()
    return {"items": items, "goods_amount": goods, "freight": freight,
            "discount": discount, "coupon_title": title, "pay_amount": pay,
            "free_freight_line": FREE_FREIGHT, "address": dict(addr) if addr else None}


@router.post("")
def create(body: dict, uid: str = Depends(current_user)):
    db = conn()
    addr = db.execute("SELECT * FROM addresses WHERE id=? AND user_id=?",
                      (body.get("address_id"), uid)).fetchone()
    if not addr:
        raise HTTPException(400, "请先选择收货地址")
    items = _pick_items(db, uid, body)
    goods_raw = sum(i["price"] * i["qty"] for i in items)
    discount, _ = _coupon_discount(db, uid, body.get("user_coupon_id"), goods_raw)
    goods, freight, discount, pay = _amounts(items, discount)

    oid = new_id()
    order_no = datetime.now().strftime("%Y%m%d%H%M%S") + oid[:6].upper()
    snapshot = {k: addr[k] for k in ("name", "phone", "province", "city", "district", "detail")}
    db.execute(
        "INSERT INTO orders(id,user_id,order_no,status,goods_amount,freight,discount,pay_amount,"
        "address_snapshot,remark) VALUES(?,?,?,?,?,?,?,?,?,?)",
        (oid, uid, order_no, "pending", goods, freight, discount, pay,
         json.dumps(snapshot, ensure_ascii=False), body.get("remark", "")))
    for it in items:
        db.execute(
            "INSERT INTO order_items(id,order_id,goods_id,spec_id,name,spec_name,image,price,qty) "
            "VALUES(?,?,?,?,?,?,?,?,?)",
            (new_id(), oid, it["goods_id"], it["spec_id"], it["name"], it["spec_name"],
             it["image"], it["price"], it["qty"]))
        db.execute("UPDATE goods_specs SET stock=stock-? WHERE id=?", (it["qty"], it["spec_id"]))
        db.execute("UPDATE goods SET stock=stock-? WHERE id=?", (it["qty"], it["goods_id"]))
        if it.get("cart_id"):
            db.execute("DELETE FROM cart_items WHERE id=?", (it["cart_id"],))
    if body.get("user_coupon_id"):
        db.execute("UPDATE user_coupons SET status='locked', order_id=? WHERE id=?",
                   (oid, body["user_coupon_id"]))
    db.commit()
    return {"id": oid, "order_no": order_no, "pay_amount": pay}


def _get_order(db, oid: str, uid: str):
    o = db.execute("SELECT * FROM orders WHERE id=? AND user_id=?", (oid, uid)).fetchone()
    if not o:
        raise HTTPException(404, "订单不存在")
    return o


@router.post("/{oid}/pay")
def pay(oid: str, body: dict, uid: str = Depends(current_user)):
    db = conn()
    o = _get_order(db, oid, uid)
    if o["status"] != "pending":
        raise HTTPException(400, "订单状态不可支付")
    db.execute("UPDATE orders SET status='paid', paid_at=datetime('now') WHERE id=?", (oid,))
    if o["discount"] > 0:
        db.execute("UPDATE user_coupons SET status='used' WHERE order_id=? AND user_id=?", (oid, uid))
    for it in db.execute("SELECT * FROM order_items WHERE order_id=?", (oid,)):
        db.execute("UPDATE goods SET sales=sales+? WHERE id=?", (it["qty"], it["goods_id"]))
    db.commit()
    return {"ok": True}


@router.post("/{oid}/ship")
def ship(oid: str, uid: str = Depends(current_user)):
    """演示用「模拟发货」：生成运单号并记录发货时刻，之后轨迹自动按时间推进。"""
    db = conn()
    o = _get_order(db, oid, uid)
    if o["status"] != "paid":
        raise HTTPException(400, "只有已付款订单可以发货（可先点确认支付）")
    no = logistics.make_tracking_no()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")  # 轨迹按本地时间推进，不能用 UTC
    db.execute("UPDATE orders SET status='shipped', shipped_at=?, tracking_no=? WHERE id=?",
               (now, no, oid))
    db.commit()
    return {"ok": True, "tracking_no": no}


@router.post("/{oid}/receive")
def receive(oid: str, uid: str = Depends(current_user)):
    db = conn()
    o = _get_order(db, oid, uid)
    if o["status"] != "shipped":
        raise HTTPException(400, "订单未到收货阶段")
    db.execute("UPDATE orders SET status='completed', finished_at=datetime('now') WHERE id=?", (oid,))
    db.commit()
    return {"ok": True}


@router.post("/{oid}/cancel")
def cancel(oid: str, uid: str = Depends(current_user)):
    db = conn()
    o = _get_order(db, oid, uid)
    if o["status"] != "pending":
        raise HTTPException(400, "只有待付款订单可取消")
    db.execute("UPDATE orders SET status='cancelled' WHERE id=?", (oid,))
    for it in db.execute("SELECT * FROM order_items WHERE order_id=?", (oid,)):
        db.execute("UPDATE goods_specs SET stock=stock+? WHERE id=?", (it["qty"], it["spec_id"]))
        db.execute("UPDATE goods SET stock=stock+? WHERE id=?", (it["qty"], it["goods_id"]))
    db.execute("UPDATE user_coupons SET status='unused', order_id=NULL WHERE order_id=?", (oid,))
    db.commit()
    return {"ok": True}


@router.get("")
def lst(status: str = "", uid: str = Depends(current_user)):
    sql = "SELECT * FROM orders WHERE user_id=?"
    args: list = [uid]
    if status == "after":  # 待发货+待收货
        sql += " AND status IN ('paid','shipped')"
    elif status:
        sql += " AND status=?"
        args.append(status)
    sql += " ORDER BY created_at DESC, rowid DESC LIMIT 100"
    db = conn()
    out = []
    for o in db.execute(sql, args):
        d = dict(o)
        d["status_text"] = STATUS_TEXT.get(d["status"], d["status"])
        d["items"] = rows(db.execute("SELECT * FROM order_items WHERE order_id=?", (d["id"],)))
        out.append(d)
    return {"orders": out}


@router.get("/{oid}")
def detail(oid: str, uid: str = Depends(current_user)):
    db = conn()
    o = _get_order(db, oid, uid)
    d = dict(o)
    d["status_text"] = STATUS_TEXT.get(d["status"], d["status"])
    d["items"] = rows(db.execute("SELECT * FROM order_items WHERE order_id=?", (oid,)))
    d["address"] = json.loads(d.pop("address_snapshot") or "{}")
    if d["status"] in ("shipped", "completed") and d.get("tracking_no"):
        d["logistics_signed"] = logistics.is_signed(
            datetime.fromisoformat(d["shipped_at"]))
    return d


@router.get("/{oid}/logistics")
def tracking(oid: str, uid: str = Depends(current_user)):
    db = conn()
    o = _get_order(db, oid, uid)
    if o["status"] not in ("shipped", "completed"):
        raise HTTPException(400, "订单尚未发货")
    addr = json.loads(o["address_snapshot"] or "{}")
    first = db.execute("SELECT g.origin FROM order_items oi JOIN goods g ON g.id=oi.goods_id "
                       "WHERE oi.order_id=? LIMIT 1", (oid,)).fetchone()
    origin = (first["origin"] if first and first["origin"] else "杭州")
    from_city = origin.split("·")[0][:3] if origin else "杭州"
    events = logistics.timeline(
        datetime.fromisoformat(o["shipped_at"]), from_city,
        addr.get("city") or addr.get("province") or "杭州")
    return {"company": logistics.COMPANY, "tracking_no": o["tracking_no"],
            "status": events[0]["status"], "events": events}
