"""茶品浏览：首屏聚合、分类、列表搜索、详情、评价读取。"""

import json

from fastapi import APIRouter, Depends, HTTPException, Query

from ..db import conn, rows
from ..security import current_user

router = APIRouter(prefix="/api")

BANNERS = [
    {"image": "/static/img/banner1.jpg", "title": "明前一手青", "sub": "西湖龙井 新茶到店", "goods_id": ""},
    {"image": "/static/img/banner2.jpg", "title": "一壶煮山水", "sub": "陈年普洱 老茶开仓", "goods_id": ""},
]

# 公历月份 → 当季主推节气茶（分类 slug）
SEASON_MAP = {
    1: ("white", "岁寒围炉 · 老白茶煮饮正当时"),
    2: ("green", "早春将启 · 明前绿茶预售"),
    3: ("green", "明前采摘 · 一年最嫩一口鲜"),
    4: ("green", "雨前春茶 · 鲜爽不输明前"),
    5: ("flower", "初夏花繁 · 茉莉窨制新茶"),
    6: ("black", "仲夏困人 · 红茶温润养胃"),
    7: ("flower", "伏天花香 · 茉莉冷泡亦清甜"),
    8: ("oolong", "立秋岩韵 · 乌龙摇青香正高"),
    9: ("oolong", "秋分茶市 · 铁观音秋茶上市"),
    10: ("black", "深秋煮水 · 滇红蜜香暖人"),
    11: ("puer", "立冬藏茶 · 普洱越陈越香"),
    12: ("white", "大雪围炉 · 三年陈寿眉煮老茶"),
}


def _goods_brief(r) -> dict:
    d = dict(r)
    d["tags"] = json.loads(d.get("tags") or "[]")
    return d


@router.get("/home")
def home(uid: str = Depends(current_user)):
    import time as _t

    m = _t.localtime().tm_mon
    slug, note = SEASON_MAP[m]
    db = conn()
    cat = db.execute("SELECT * FROM categories WHERE slug=?", (slug,)).fetchone()
    term_goods = db.execute(
        "SELECT * FROM goods WHERE cat_id=? ORDER BY sales DESC LIMIT 3", (cat["id"],)
    ).fetchall() if cat else []
    return {
        "banners": BANNERS,
        "categories": rows(db.execute("SELECT * FROM categories ORDER BY sort")),
        "season": {"note": note, "goods": [_goods_brief(r) for r in term_goods]},
        "hot": [_goods_brief(r) for r in db.execute(
            "SELECT * FROM goods ORDER BY sales DESC LIMIT 6")],
        "new": [_goods_brief(r) for r in db.execute(
            "SELECT * FROM goods ORDER BY created_at DESC, rowid DESC LIMIT 6")],
        "article": rows(db.execute(
            "SELECT id,title,tag,summary,cover FROM articles ORDER BY created_at DESC LIMIT 3")),
    }


@router.get("/categories")
def categories(uid: str = Depends(current_user)):
    return {"categories": rows(conn().execute("SELECT * FROM categories ORDER BY sort"))}


@router.get("/goods")
def goods_list(cat: str = "", kw: str = "", sort: str = "",
               offset: int = 0, limit: int = 10,
               uid: str = Depends(current_user)):
    limit = min(max(limit, 1), 50)
    where, args = [], []
    if cat:
        where.append("g.cat_id=(SELECT id FROM categories WHERE slug=?)")
        args.append(cat)
    if kw:
        where.append("(g.name LIKE ? OR g.subtitle LIKE ? OR g.origin LIKE ? OR g.tags LIKE ?)")
        like = f"%{kw}%"
        args += [like, like, like, like]
    sql = "SELECT g.* FROM goods g"
    if where:
        sql += " WHERE " + " AND ".join(where)
    order = {"price_asc": "g.price ASC", "price_desc": "g.price DESC",
             "new": "g.created_at DESC, g.rowid DESC"}.get(sort, "g.sales DESC")
    sql += f" ORDER BY {order} LIMIT ? OFFSET ?"
    args += [limit, offset]
    db = conn()
    total = db.execute(
        "SELECT COUNT(*) c FROM goods g" + (" WHERE " + " AND ".join(where) if where else ""),
        args[:-2]).fetchone()["c"]
    return {"total": total, "goods": [_goods_brief(r) for r in db.execute(sql, args)]}


@router.get("/goods/{gid}")
def goods_detail(gid: str, uid: str = Depends(current_user)):
    db = conn()
    g = db.execute("SELECT * FROM goods WHERE id=?", (gid,)).fetchone()
    if not g:
        raise HTTPException(404, "茶品不存在")
    d = _goods_brief(g)
    try:
        d["brew"] = json.loads(d.get("brew") or "{}")
    except (ValueError, TypeError):
        d["brew"] = {}
    d["specs"] = rows(db.execute(
        "SELECT id,name,price,stock FROM goods_specs WHERE goods_id=? ORDER BY price", (gid,)))
    d["category"] = db.execute(
        "SELECT name,slug FROM categories WHERE id=?", (g["cat_id"],)).fetchone()["name"]
    fav = db.execute(
        "SELECT 1 f FROM favorites WHERE user_id=? AND goods_id=?", (uid, gid)).fetchone()
    d["favorited"] = bool(fav)
    rv = db.execute(
        "SELECT COUNT(*) c, IFNULL(AVG(stars),0) a FROM reviews WHERE goods_id=?", (gid,)).fetchone()
    d["review_count"] = rv["c"]
    d["review_avg"] = round(rv["a"], 1) if rv["c"] else 0
    d["related"] = [_goods_brief(r) for r in db.execute(
        "SELECT * FROM goods WHERE cat_id=? AND id<>? ORDER BY sales DESC LIMIT 4",
        (g["cat_id"], gid))]
    d["reviews"] = rows(db.execute(
        "SELECT nickname,stars,content,created_at FROM reviews WHERE goods_id=? "
        "ORDER BY created_at DESC LIMIT 5", (gid,)))
    return d


@router.get("/goods/{gid}/reviews")
def goods_reviews(gid: str, uid: str = Depends(current_user)):
    return {"reviews": rows(conn().execute(
        "SELECT nickname,stars,content,created_at FROM reviews WHERE goods_id=? "
        "ORDER BY created_at DESC", (gid,)))}
