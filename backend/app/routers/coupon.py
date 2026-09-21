"""优惠券：可领列表、我的券包。领取即占库存。"""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ..db import conn, new_id, rows
from ..security import current_user

router = APIRouter(prefix="/api")


@router.get("/coupons")
def available(uid: str = Depends(current_user)):
    db = conn()
    taken = {r["coupon_id"] for r in db.execute(
        "SELECT coupon_id FROM user_coupons WHERE user_id=?", (uid,))}
    out = rows(db.execute("SELECT * FROM coupons"))
    for c in out:
        c["taken"] = c["id"] in taken
    return {"coupons": out}


@router.get("/my_coupons")
def mine(uid: str = Depends(current_user)):
    return {"coupons": rows(conn().execute(
        "SELECT uc.id, uc.status, uc.order_id, c.title, c.threshold, c.discount, "
        "datetime(uc.created_at, '+' || c.valid_days || ' days') AS expire_at "
        "FROM user_coupons uc JOIN coupons c ON c.id=uc.coupon_id "
        "WHERE uc.user_id=? ORDER BY uc.status, uc.created_at DESC", (uid,)))}


class TakeBody(BaseModel):
    coupon_id: str


@router.post("/coupons/take")
def take(body: TakeBody, uid: str = Depends(current_user)):
    db = conn()
    c = db.execute("SELECT * FROM coupons WHERE id=?", (body.coupon_id,)).fetchone()
    if not c:
        raise HTTPException(404, "券不存在")
    if db.execute("SELECT 1 FROM user_coupons WHERE user_id=? AND coupon_id=?",
                  (uid, body.coupon_id)).fetchone():
        raise HTTPException(400, "已领过这张券")
    got = db.execute("SELECT COUNT(*) n FROM user_coupons WHERE coupon_id=?",
                     (body.coupon_id,)).fetchone()["n"]
    if got >= c["total"]:
        raise HTTPException(400, "券已被领完")
    db.execute("INSERT INTO user_coupons(id,user_id,coupon_id) VALUES(?,?,?)",
               (new_id(), uid, body.coupon_id))
    db.commit()
    return {"ok": True}
