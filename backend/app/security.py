import jwt
from fastapi import HTTPException, Request

from .config import CONFIG


def current_user(request: Request) -> str:
    auth = request.headers.get("Authorization", "")
    token = auth.removeprefix("Bearer ").strip()
    try:
        return jwt.decode(token, CONFIG["jwtSecret"], algorithms=["HS256"])["uid"]
    except Exception:
        raise HTTPException(401, "登录已失效，请重新进入小程序")
