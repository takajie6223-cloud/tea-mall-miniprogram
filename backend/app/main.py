from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .db import init_db
from .routers import address, auth, cart, content, coupon, fav, goods, order

app = FastAPI(title="一叶春秋·茶叶商城后端", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 开发期放开，真机调试用
    allow_methods=["*"],
    allow_headers=["*"],
)
for r in (auth, goods, fav, cart, address, coupon, order, content):
    app.include_router(r.router)


@app.on_event("startup")
def _startup():
    init_db()


@app.get("/api/health")
def health():
    return {"ok": True, "name": "tea-mp"}
