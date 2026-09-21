"""藏茶阁：收藏增删查。列表带降价标记（现价低于 original_price）。"""

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from ..db import conn, rows
from ..security import current_user

router = APIRouter(prefix="/api/favorites")


class FavBody(BaseModel):
    goods_id: str


@router.get("")
def list_favs(uid: str = Depends(current_user)):
    return {"goods": rows(conn().execute(
        "SELECT g.*, (g.original_price > g.price) AS cut_price FROM favorites f "
        "JOIN goods g ON g.id=f.goods_id WHERE f.user_id=? "
        "ORDER BY f.created_at DESC", (uid,)))}


@router.post("")
def add(body: FavBody, uid: str = Depends(current_user)):
    conn().execute(
        "INSERT OR IGNORE INTO favorites(user_id, goods_id) VALUES(?,?)", (uid, body.goods_id))
    conn().commit()
    return {"ok": True}


@router.delete("/{goods_id}")
def remove(goods_id: str, uid: str = Depends(current_user)):
    conn().execute(
        "DELETE FROM favorites WHERE user_id=? AND goods_id=?", (uid, goods_id))
    conn().commit()
    return {"ok": True}
