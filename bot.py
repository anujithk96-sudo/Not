import asyncio
import json
import logging
import os
import re
import sqlite3
from datetime import datetime, timezone
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from pyrogram import Client, filters
from pyrogram.types import Message

load_dotenv()

API_ID = int(os.getenv("API_ID", "0"))
API_HASH = os.getenv("API_HASH", "")
BOT_TOKEN = os.getenv("BOT_TOKEN", "")
ADMIN_IDS = {int(x.strip()) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip().isdigit()}
CHECK_INTERVAL = max(5, int(os.getenv("CHECK_INTERVAL_MINUTES", "15")))
DB_PATH = os.getenv("DB_PATH", "data/bot.db")

if not API_ID or not API_HASH or not BOT_TOKEN:
    raise RuntimeError("Set API_ID, API_HASH and BOT_TOKEN in the .env file.")

os.makedirs(os.path.dirname(DB_PATH) or ".", exist_ok=True)
logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
log = logging.getLogger("ott-notifier")

app = Client("jiohotstar_notifier", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN)

def db():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with db() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS shows (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            url TEXT UNIQUE NOT NULL,
            title TEXT,
            added_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS subscriptions (
            user_id INTEGER NOT NULL,
            show_id INTEGER NOT NULL,
            PRIMARY KEY(user_id, show_id)
        );
        CREATE TABLE IF NOT EXISTS seen_episodes (
            url TEXT PRIMARY KEY,
            show_id INTEGER NOT NULL,
            title TEXT,
            first_seen TEXT NOT NULL
        );
        """)

def is_admin(uid):
    return uid in ADMIN_IDS

def clean_text(value):
    return re.sub(r"\s+", " ", value or "").strip()

def canonical_url(url):
    p = urlparse(url)
    if p.scheme not in ("http", "https") or not p.netloc:
        return None
    if p.netloc.lower() not in ("hotstar.com", "www.hotstar.com", "jiohotstar.com", "www.jiohotstar.com"):
        return None
    return url.split("?")[0].rstrip("/")

def extract_page(url):
    """Read only publicly accessible page metadata. Does not access DRM streams."""
    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; OTT-Notification-Bot/1.0)",
        "Accept-Language": "en-IN,en;q=0.9"
    }
    response = requests.get(url, headers=headers, timeout=25)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")

    title = ""
    for selector, attr in [
        ('meta[property="og:title"]', "content"),
        ('meta[name="twitter:title"]', "content"),
        ("title", None),
    ]:
        node = soup.select_one(selector)
        if node:
            title = clean_text(node.get(attr) if attr else node.get_text(" ", strip=True))
            if title:
                break

    description = ""
    node = soup.select_one('meta[property="og:description"]')
    if node:
        description = clean_text(node.get("content"))

    candidates = {}
    for a in soup.find_all("a", href=True):
        href = urljoin(url, a["href"])
        href = canonical_url(href)
        label = clean_text(a.get_text(" ", strip=True))
        if not href or href == canonical_url(url):
            continue
        # Keep links that look like episode/watch pages; provider page structure can change.
        path = urlparse(href).path.lower()
        if any(word in path for word in ("/watch", "/episode", "/episodes")):
            candidates[href] = label or "New episode"

    # Also read JSON-LD item links when exposed by the public page.
    for script in soup.find_all("script", type="application/ld+json"):
        try:
            payload = json.loads(script.string or script.get_text())
        except Exception:
            continue
        stack = payload if isinstance(payload, list) else [payload]
        while stack:
            item = stack.pop()
            if isinstance(item, dict):
                item_url = item.get("url") or item.get("@id")
                item_name = clean_text(item.get("name") or item.get("headline"))
                if isinstance(item_url, str):
                    resolved = canonical_url(urljoin(url, item_url))
                    if resolved and resolved != canonical_url(url):
                        candidates[resolved] = item_name or candidates.get(resolved) or "New episode"
                stack.extend(v for v in item.values() if isinstance(v, (dict, list)))
            elif isinstance(item, list):
                stack.extend(item)

    return title, description, candidates

def get_show(show_id):
    with db() as con:
        return con.execute("SELECT * FROM shows WHERE id=?", (show_id,)).fetchone()

async def check_all():
    with db() as con:
        shows = con.execute("SELECT * FROM shows").fetchall()
    for show in shows:
        try:
            title, description, episodes = await asyncio.to_thread(extract_page, show["url"])
            if title:
                with db() as con:
                    con.execute("UPDATE shows SET title=? WHERE id=?", (title, show["id"]))
            for ep_url, ep_title in episodes.items():
                with db() as con:
                    exists = con.execute("SELECT 1 FROM seen_episodes WHERE url=?", (ep_url,)).fetchone()
                    if exists:
                        continue
                    con.execute(
                        "INSERT OR IGNORE INTO seen_episodes(url, show_id, title, first_seen) VALUES(?,?,?,?)",
                        (ep_url, show["id"], ep_title, datetime.now(timezone.utc).isoformat())
                    )
                    subscribers = con.execute(
                        "SELECT user_id FROM subscriptions WHERE show_id=?", (show["id"],)
                    ).fetchall()
                show_name = title or show["title"] or f"Show {show['id']}"
                text = (
                    "⚡ #First_On_Hotstar\n\n"
                    f"<b>Serial Name:</b> {show_name}\n"
                    f"<b>Episode Name:</b> {ep_title or 'N/A'}\n"
                    "<b>Episode Number:</b> N/A\n"
                    "<b>Season Number:</b> N/A\n"
                    "<b>From OTT:</b> JioHotstar\n"
                    "<b>Language:</b> N/A\n"
                    f"<b>Release Date:</b> {datetime.now().strftime('%d %b, %Y')} (detected)\n"
                    f"<b>Link:</b> <a href=\"{ep_url}\">Open on JioHotstar</a>\n\n"
                    "Thanks for using OTT Notification Bot 🔥"
                )
                for sub in subscribers:
                    try:
                        await app.send_message(sub["user_id"], text, disable_web_page_preview=True)
                    except Exception as e:
                        log.warning("Could not notify %s: %s", sub["user_id"], e)
        except Exception as e:
            log.warning("Could not check show %s (%s): %s", show["id"], show["url"], e)

@app.on_message(filters.command("start") & filters.private)
async def start(_, message: Message):
    await message.reply_text(
        "Welcome to JioHotstar OTT Notification Bot!\n\n"
        "1. Send /shows to browse shows.\n"
        "2. Send /subscribe <show_id> to receive new-link alerts.\n"
        "3. Send /mysubs to view subscriptions.\n"
        "4. Send /unsubscribe <show_id> to stop alerts.\n\n"
        "Admins: /addshow <JioHotstar show URL>\n"
        "This bot monitors publicly visible page links only. It does not download or bypass DRM-protected video."
    )

@app.on_message(filters.command("addshow") & filters.private)
async def addshow(_, message: Message):
    if not is_admin(message.from_user.id):
        return await message.reply_text("Only bot admins can add shows.")
    if len(message.command) < 2:
        return await message.reply_text("Usage: /addshow https://www.hotstar.com/in/shows/...")
    url = canonical_url(message.text.split(maxsplit=1)[1].strip())
    if not url:
        return await message.reply_text("Please provide a valid public JioHotstar show URL.")
    try:
        title, _, _ = await asyncio.to_thread(extract_page, url)
    except Exception as e:
        return await message.reply_text(
            "The page could not be read right now. The URL may require JavaScript, login, or may block automated requests.\n"
            f"Details: {clean_text(str(e))[:250]}"
        )
    with db() as con:
        cur = con.execute(
            "INSERT OR IGNORE INTO shows(url, title, added_at) VALUES(?,?,?)",
            (url, title or "JioHotstar show", datetime.now(timezone.utc).isoformat())
        )
        row = con.execute("SELECT id FROM shows WHERE url=?", (url,)).fetchone()
    await message.reply_text(f"Show saved.\nID: {row['id']}\nName: {title or 'N/A'}\n\nUse /shows to view it.")

@app.on_message(filters.command("shows") & filters.private)
async def shows(_, message: Message):
    with db() as con:
        rows = con.execute("SELECT id, title, url FROM shows ORDER BY id").fetchall()
    if not rows:
        return await message.reply_text("No shows added yet. Ask the bot admin to use /addshow.")
    text = ["📺 <b>Available Shows</b>\n"]
    for row in rows:
        text.append(f"<b>{row['id']}. {row['title'] or 'JioHotstar show'}</b>\n{row['url']}")
    await message.reply_text("\n\n".join(text), disable_web_page_preview=True)

@app.on_message(filters.command("subscribe") & filters.private)
async def subscribe(_, message: Message):
    if len(message.command) < 2 or not message.command[1].isdigit():
        return await message.reply_text("Usage: /subscribe <show_id>\nUse /shows to get the ID.")
    sid = int(message.command[1])
    if not get_show(sid):
        return await message.reply_text("Show ID not found. Use /shows.")
    with db() as con:
        con.execute("INSERT OR IGNORE INTO subscriptions(user_id, show_id) VALUES(?,?)", (message.from_user.id, sid))
    await message.reply_text("Subscribed! I will send an alert when a new episode link is detected.")

@app.on_message(filters.command("unsubscribe") & filters.private)
async def unsubscribe(_, message: Message):
    if len(message.command) < 2 or not message.command[1].isdigit():
        return await message.reply_text("Usage: /unsubscribe <show_id>")
    with db() as con:
        cur = con.execute("DELETE FROM subscriptions WHERE user_id=? AND show_id=?",
                          (message.from_user.id, int(message.command[1])))
    await message.reply_text("Unsubscribed." if cur.rowcount else "That subscription was not found.")

@app.on_message(filters.command("mysubs") & filters.private)
async def mysubs(_, message: Message):
    with db() as con:
        rows = con.execute(
            "SELECT s.id, s.title FROM subscriptions x JOIN shows s ON s.id=x.show_id WHERE x.user_id=?",
            (message.from_user.id,)
        ).fetchall()
    if not rows:
        return await message.reply_text("You have no subscriptions. Use /shows and /subscribe <show_id>.")
    await message.reply_text("📌 Your subscriptions:\n" + "\n".join(
        f"{r['id']}. {r['title'] or 'JioHotstar show'}" for r in rows
    ))

async def monitor_loop():
    while True:
        await check_all()
        await asyncio.sleep(CHECK_INTERVAL * 60)

async def main():
    init_db()
    await app.start()
    log.info("Bot started. Checking every %s minutes.", CHECK_INTERVAL)
    task = asyncio.create_task(monitor_loop())
    try:
        await asyncio.Event().wait()
    finally:
        task.cancel()
        await app.stop()

if __name__ == "__main__":
    asyncio.run(main())
