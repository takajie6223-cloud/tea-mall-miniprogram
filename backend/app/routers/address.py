"""收货地址 CRUD。"""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ..db import conn, new_id, rows
from ..security import current_user

router = APIRouter(prefix="/api/addresses")


class AddrBody(BaseModel):
    name: str
    phone: str
    province: str = ""
    city: str = ""
    district: str = ""
    detail: str
    is_default: bool = False


def _check(body: AddrBody):
    if not body.name or not body.phone or not body.detail:
        raise HTTPException(400, "收件人、电话、详细地址必填")
    clean = body.phone.strip().replace(" ", "").replace("-", "")
    if clean.startswith("+86"):
        clean = clean[3:]
    if not (clean.isdigit() and len(clean) == 11):
        raise HTTPException(400, "手机号格式不对")


@router.get("")
def lst(uid: str = Depends(current_user)):
    return {"addresses": rows(conn().execute(
        "SELECT * FROM addresses WHERE user_id=? ORDER BY is_default DESC, created_at DESC", (uid,)))}


@router.get("/{aid}")
def get_one(aid: str, uid: str = Depends(current_user)):
    db = conn()
    addr = db.execute("SELECT * FROM addresses WHERE id=? AND user_id=?", (aid, uid)).fetchone()
    if not addr:
        raise HTTPException(404, "地址不存在")
    return {"address": dict(addr)}


@router.post("")
def create(body: AddrBody, uid: str = Depends(current_user)):
    _check(body)
    db = conn()
    aid = new_id()
    if body.is_default or not db.execute(
            "SELECT 1 FROM addresses WHERE user_id=?", (uid,)).fetchone():
        db.execute("UPDATE addresses SET is_default=0 WHERE user_id=?", (uid,))
        body.is_default = True
    db.execute(
        "INSERT INTO addresses(id,user_id,name,phone,province,city,district,detail,is_default) "
        "VALUES(?,?,?,?,?,?,?,?,?)",
        (aid, uid, body.name, body.phone, body.province, body.city, body.district,
         body.detail, 1 if body.is_default else 0))
    db.commit()
    return {"id": aid}


@router.put("/{aid}")
def update(aid: str, body: AddrBody, uid: str = Depends(current_user)):
    _check(body)
    db = conn()
    if body.is_default:
        db.execute("UPDATE addresses SET is_default=0 WHERE user_id=?", (uid,))
    n = db.execute(
        "UPDATE addresses SET name=?,phone=?,province=?,city=?,district=?,detail=?,is_default=? "
        "WHERE id=? AND user_id=?",
        (body.name, body.phone, body.province, body.city, body.district, body.detail,
         1 if body.is_default else 0, aid, uid)).rowcount
    db.commit()
    if not n:
        raise HTTPException(404, "地址不存在")
    return {"ok": True}


@router.delete("/{aid}")
def remove(aid: str, uid: str = Depends(current_user)):
    conn().execute("DELETE FROM addresses WHERE id=? AND user_id=?", (aid, uid))
    conn().commit()
    return {"ok": True}
