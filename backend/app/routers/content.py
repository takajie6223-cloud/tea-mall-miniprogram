"""茶知识文章 + 用户评价提交。"""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ..db import conn, new_id, rows
from ..security import current_user

router = APIRouter(prefix="/api")


@router.get("/articles")
def articles(uid: str = Depends(current_user)):
    return {"articles": rows(conn().execute(
        "SELECT id,title,tag,summary,cover,created_at FROM articles ORDER BY created_at DESC"))}


@router.get("/articles/{aid}")
def article(aid: str, uid: str = Depends(current_user)):
    a = conn().execute("SELECT * FROM articles WHERE id=?", (aid,)).fetchone()
    if not a:
        raise HTTPException(404, "文章不存在")
    return dict(a)


class ReviewBody(BaseModel):
    goods_id: str
    order_id: str = ""
    stars: int = 5
    content: str


@router.post("/reviews")
def add_review(body: ReviewBody, uid: str = Depends(current_user)):
    if not (1 <= body.stars <= 5):
        raise HTTPException(400, "星级 1-5")
    if not body.content.strip():
        raise HTTPException(400, "评价内容不能为空")
    db = conn()
    u = db.execute("SELECT nickname FROM users WHERE id=?", (uid,)).fetchone()
    db.execute(
        "INSERT INTO reviews(id,goods_id,user_id,order_id,nickname,stars,content) "
        "VALUES(?,?,?,?,?,?,?)",
        (new_id(), body.goods_id, uid, body.order_id,
         (u["nickname"] if u else "茶友") + "", body.stars, body.content.strip()))
    db.commit()
    return {"ok": True}


@router.get("/profile")
def profile(uid: str = Depends(current_user)):
    db = conn()
    u = db.execute("SELECT id,nickname,created_at FROM users WHERE id=?", (uid,)).fetchone()
    if not u:
        raise HTTPException(401, "用户不存在或登录已失效")
    def cnt(sql):
        return db.execute(sql, (uid,)).fetchone()["c"]
    return {
        "user": dict(u),
        "counts": {
            "pending": cnt("SELECT COUNT(*) c FROM orders WHERE user_id=? AND status='pending'"),
            "paid": cnt("SELECT COUNT(*) c FROM orders WHERE user_id=? AND status='paid'"),
            "shipped": cnt("SELECT COUNT(*) c FROM orders WHERE user_id=? AND status='shipped'"),
            "completed": cnt("SELECT COUNT(*) c FROM orders WHERE user_id=? AND status='completed'"),
            "favorites": cnt("SELECT COUNT(*) c FROM favorites WHERE user_id=?"),
            "cart": cnt("SELECT COUNT(*) c FROM cart_items WHERE user_id=?"),
            "coupons": cnt("SELECT COUNT(*) c FROM user_coupons WHERE user_id=? AND status='unused'"),
            "reviews": cnt("SELECT COUNT(*) c FROM reviews WHERE user_id=?"),
        },
    }
