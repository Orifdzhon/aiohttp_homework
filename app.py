import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from aiohttp import web

DATABASE = Path(__file__).with_name("ads.sqlite3")
FIELDS = ("title", "description", "owner")


def init_db(database=DATABASE):
    with sqlite3.connect(database) as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS advertisements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                created_at TEXT NOT NULL,
                owner TEXT NOT NULL
            )
        """)


def serialize(row):
    return {"id": row[0], "title": row[1], "description": row[2], "created_at": row[3], "owner": row[4]}


async def read_payload(request, required_fields=()):
    try:
        payload = await request.json()
    except (json.JSONDecodeError, ValueError):
        raise web.HTTPBadRequest(text='{"error":"Ожидается JSON-объект"}', content_type="application/json")
    if not isinstance(payload, dict):
        raise web.HTTPBadRequest(text='{"error":"Ожидается JSON-объект"}', content_type="application/json")
    for field in required_fields:
        if not isinstance(payload.get(field), str) or not payload[field].strip():
            raise web.HTTPBadRequest(
                text=json.dumps({"error": f"Поле '{field}' должно быть непустой строкой"}, ensure_ascii=False),
                content_type="application/json",
            )
    return payload


async def list_ads(request):
    with sqlite3.connect(request.app["database"]) as db:
        rows = db.execute("SELECT * FROM advertisements ORDER BY id").fetchall()
    return web.json_response([serialize(row) for row in rows])


async def create_ad(request):
    payload = await read_payload(request, FIELDS)
    created_at = datetime.now(timezone.utc).isoformat()
    values = tuple(payload[field].strip() for field in FIELDS)
    with sqlite3.connect(request.app["database"]) as db:
        cursor = db.execute(
            "INSERT INTO advertisements (title, description, created_at, owner) VALUES (?, ?, ?, ?)",
            (values[0], values[1], created_at, values[2]),
        )
        row = db.execute("SELECT * FROM advertisements WHERE id = ?", (cursor.lastrowid,)).fetchone()
    return web.json_response(serialize(row), status=201)


async def get_ad(request):
    ad_id = int(request.match_info["ad_id"])
    with sqlite3.connect(request.app["database"]) as db:
        row = db.execute("SELECT * FROM advertisements WHERE id = ?", (ad_id,)).fetchone()
    if row is None:
        raise web.HTTPNotFound(text='{"error":"Объявление не найдено"}', content_type="application/json")
    return web.json_response(serialize(row))


async def update_ad(request):
    ad_id = int(request.match_info["ad_id"])
    payload = await read_payload(request, FIELDS if request.method == "PUT" else ())
    updates = {}
    for field in FIELDS:
        if field in payload:
            if not isinstance(payload[field], str) or not payload[field].strip():
                raise web.HTTPBadRequest(
                    text=json.dumps({"error": f"Поле '{field}' должно быть непустой строкой"}, ensure_ascii=False),
                    content_type="application/json",
                )
            updates[field] = payload[field].strip()
    if not updates:
        raise web.HTTPBadRequest(
            text='{"error":"Укажите хотя бы одно поле для изменения"}', content_type="application/json"
        )
    with sqlite3.connect(request.app["database"]) as db:
        if db.execute("SELECT id FROM advertisements WHERE id = ?", (ad_id,)).fetchone() is None:
            raise web.HTTPNotFound(text='{"error":"Объявление не найдено"}', content_type="application/json")
        assignment = ", ".join(f"{field} = ?" for field in updates)
        db.execute(f"UPDATE advertisements SET {assignment} WHERE id = ?", (*updates.values(), ad_id))
        row = db.execute("SELECT * FROM advertisements WHERE id = ?", (ad_id,)).fetchone()
    return web.json_response(serialize(row))


async def delete_ad(request):
    ad_id = int(request.match_info["ad_id"])
    with sqlite3.connect(request.app["database"]) as db:
        cursor = db.execute("DELETE FROM advertisements WHERE id = ?", (ad_id,))
        if cursor.rowcount == 0:
            raise web.HTTPNotFound(text='{"error":"Объявление не найдено"}', content_type="application/json")
    return web.Response(status=204)


def create_app(database=DATABASE):
    init_db(database)
    app = web.Application()
    app["database"] = str(database)
    app.router.add_get("/ads", list_ads)
    app.router.add_post("/ads", create_ad)
    app.router.add_get(r"/ads/{ad_id:\d+}", get_ad)
    app.router.add_put(r"/ads/{ad_id:\d+}", update_ad)
    app.router.add_patch(r"/ads/{ad_id:\d+}", update_ad)
    app.router.add_delete(r"/ads/{ad_id:\d+}", delete_ad)
    return app


if __name__ == "__main__":
    web.run_app(create_app(), host="127.0.0.1", port=8080)

