"""茶篮（购物车）。"""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ..db import conn, new_id, rows
from ..security import current_user

router = APIRouter(prefix="/api/cart")


def _cart(uid):
    return rows(conn().execute(
        "SELECT c.id, c.qty, c.goods_id, c.spec_id, g.name, g.image, g.stock AS g_stock, "
        "g.sales, s.name AS spec_name, s.price, s.stock AS stock "
        "FROM cart_items c JOIN goods g ON g.id=c.goods_id "
        "JOIN goods_specs s ON s.id=c.spec_id WHERE c.user_id=? "
        "ORDER BY c.created_at DESC", (uid,)))


@router.get("")
def cart(uid: str = Depends(current_user)):
    items = _cart(uid)
    for it in items:
        it["checked"] = True
    return {"items": items, "count": sum(i["qty"] for i in items)}


class AddBody(BaseModel):
    goods_id: str
    spec_id: str
    qty: int = 1


@router.post("")
def add(body: AddBody, uid: str = Depends(current_user)):
    db = conn()
    spec = db.execute("SELECT * FROM goods_specs WHERE id=? AND goods_id=?",
                      (body.spec_id, body.goods_id)).fetchone()
    if not spec:
        raise HTTPException(404, "规格不存在")
    old = db.execute("SELECT * FROM cart_items WHERE user_id=? AND spec_id=?",
                     (uid, body.spec_id)).fetchone()
    if old:
        db.execute("UPDATE cart_items SET qty=qty+? WHERE id=?", (body.qty, old["id"]))
    else:
        db.execute("INSERT INTO cart_items(id,user_id,goods_id,spec_id,qty) VALUES(?,?,?,?,?)",
                   (new_id(), uid, body.goods_id, body.spec_id, body.qty))
    db.commit()
    return {"ok": True, "count": sum(i["qty"] for i in _cart(uid))}


class QtyBody(BaseModel):
    qty: int


@router.patch("/{item_id}")
def set_qty(item_id: str, body: QtyBody, uid: str = Depends(current_user)):
    db = conn()
    if body.qty <= 0:
        db.execute("DELETE FROM cart_items WHERE id=? AND user_id=?", (item_id, uid))
    else:
        db.execute("UPDATE cart_items SET qty=? WHERE id=? AND user_id=?", (body.qty, item_id, uid))
    db.commit()
    return {"ok": True}


@router.delete("/{item_id}")
def remove(item_id: str, uid: str = Depends(current_user)):
    conn().execute("DELETE FROM cart_items WHERE id=? AND user_id=?", (item_id, uid))
    conn().commit()
    return {"ok": True}
