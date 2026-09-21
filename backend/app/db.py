import sqlite3
import threading
import uuid
from pathlib import Path

from .config import DB_PATH

_local = threading.local()


def conn() -> sqlite3.Connection:
    c = getattr(_local, "conn", None)
    if c is None:
        Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
        c = sqlite3.connect(DB_PATH, check_same_thread=False)
        c.row_factory = sqlite3.Row
        c.execute("PRAGMA journal_mode=WAL")
        _local.conn = c
    return c


def new_id() -> str:
    return uuid.uuid4().hex


def rows(cur) -> list[dict]:
    return [dict(r) for r in cur.fetchall()]


SCHEMA = """
CREATE TABLE IF NOT EXISTS users(
  id TEXT PRIMARY KEY, openid TEXT UNIQUE, nickname TEXT, created_at TEXT DEFAULT (datetime('now')));
CREATE TABLE IF NOT EXISTS categories(
  id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, slug TEXT UNIQUE,
  en TEXT, intro TEXT, image TEXT, sort INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS goods(
  id TEXT PRIMARY KEY, cat_id INTEGER NOT NULL, name TEXT NOT NULL, subtitle TEXT,
  origin TEXT, season TEXT, ferment INTEGER DEFAULT 0, price REAL NOT NULL,
  original_price REAL, stock INTEGER DEFAULT 100, sales INTEGER DEFAULT 0,
  tags TEXT, story TEXT, brew TEXT, image TEXT, created_at TEXT DEFAULT (datetime('now')));
CREATE TABLE IF NOT EXISTS goods_specs(
  id TEXT PRIMARY KEY, goods_id TEXT NOT NULL, name TEXT, price REAL NOT NULL, stock INTEGER DEFAULT 50);
CREATE TABLE IF NOT EXISTS favorites(
  user_id TEXT NOT NULL, goods_id TEXT NOT NULL, created_at TEXT DEFAULT (datetime('now')),
  PRIMARY KEY(user_id, goods_id));
CREATE TABLE IF NOT EXISTS cart_items(
  id TEXT PRIMARY KEY, user_id TEXT NOT NULL, goods_id TEXT NOT NULL, spec_id TEXT NOT NULL,
  qty INTEGER NOT NULL DEFAULT 1, created_at TEXT DEFAULT (datetime('now')));
CREATE TABLE IF NOT EXISTS addresses(
  id TEXT PRIMARY KEY, user_id TEXT NOT NULL, name TEXT, phone TEXT,
  province TEXT, city TEXT, district TEXT, detail TEXT,
  is_default INTEGER DEFAULT 0, created_at TEXT DEFAULT (datetime('now')));
CREATE TABLE IF NOT EXISTS coupons(
  id TEXT PRIMARY KEY, title TEXT, threshold REAL, discount REAL, valid_days INTEGER DEFAULT 30, total INTEGER DEFAULT 100);
CREATE TABLE IF NOT EXISTS user_coupons(
  id TEXT PRIMARY KEY, user_id TEXT NOT NULL, coupon_id TEXT NOT NULL,
  status TEXT DEFAULT 'unused', order_id TEXT, created_at TEXT DEFAULT (datetime('now')));
CREATE TABLE IF NOT EXISTS orders(
  id TEXT PRIMARY KEY, user_id TEXT NOT NULL, order_no TEXT, status TEXT DEFAULT 'pending',
  goods_amount REAL, freight REAL, discount REAL, pay_amount REAL,
  address_snapshot TEXT, remark TEXT, tracking_no TEXT,
  created_at TEXT DEFAULT (datetime('now')), paid_at TEXT, shipped_at TEXT, finished_at TEXT);
CREATE TABLE IF NOT EXISTS order_items(
  id TEXT PRIMARY KEY, order_id TEXT NOT NULL, goods_id TEXT, spec_id TEXT,
  name TEXT, spec_name TEXT, image TEXT, price REAL, qty INTEGER);
CREATE TABLE IF NOT EXISTS reviews(
  id TEXT PRIMARY KEY, goods_id TEXT NOT NULL, user_id TEXT NOT NULL, order_id TEXT,
  nickname TEXT, stars INTEGER DEFAULT 5, content TEXT, created_at TEXT DEFAULT (datetime('now')));
CREATE TABLE IF NOT EXISTS articles(
  id TEXT PRIMARY KEY, title TEXT, tag TEXT, summary TEXT, cover TEXT, body TEXT,
  created_at TEXT DEFAULT (datetime('now')));
"""


def init_db() -> None:
    conn().executescript(SCHEMA)
    conn().commit()
