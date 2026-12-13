import aiosqlite
from config import DATABASE_PATH

async def init_db():
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS groups (
                chat_id INTEGER PRIMARY KEY,
                welcome_enabled INTEGER DEFAULT 1,
                welcome_text TEXT DEFAULT 'Bem-vindo(a) {mention} ao grupo!',
                rules TEXT DEFAULT 'Regras ainda não definidas. Use /setrules',
                warn_limit INTEGER DEFAULT 3,
                anti_flood INTEGER DEFAULT 1,
                antiflood_limit INTEGER DEFAULT 5,
                antiflood_time INTEGER DEFAULT 8
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS warns (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id INTEGER,
                user_id INTEGER,
                reason TEXT,
                warned_by INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS muted (
                chat_id INTEGER,
                user_id INTEGER,
                until TIMESTAMP,
                PRIMARY KEY (chat_id, user_id)
            )
        """)
        await db.commit()


async def ensure_group(chat_id: int):
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute(
            "INSERT OR IGNORE INTO groups (chat_id) VALUES (?)",
            (chat_id,)
        )
        await db.commit()


async def get_group_settings(chat_id: int) -> dict:
    await ensure_group(chat_id)
    async with aiosqlite.connect(DATABASE_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM groups WHERE chat_id = ?", (chat_id,)) as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else {}


async def update_group_setting(chat_id: int, key: str, value):
    await ensure_group(chat_id)
    allowed = {
        "welcome_enabled", "welcome_text", "rules",
        "warn_limit", "anti_flood", "antiflood_limit", "antiflood_time"
    }
    if key not in allowed:
        return False
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute(f"UPDATE groups SET {key} = ? WHERE chat_id = ?", (value, chat_id))
        await db.commit()
    return True


async def add_warn(chat_id: int, user_id: int, reason: str, warned_by: int) -> int:
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute(
            "INSERT INTO warns (chat_id, user_id, reason, warned_by) VALUES (?, ?, ?, ?)",
            (chat_id, user_id, reason, warned_by)
        )
        await db.commit()
        async with db.execute(
            "SELECT COUNT(*) FROM warns WHERE chat_id = ? AND user_id = ?",
            (chat_id, user_id)
        ) as cursor:
            count = (await cursor.fetchone())[0]
            return count


async def get_warns(chat_id: int, user_id: int) -> list:
    async with aiosqlite.connect(DATABASE_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM warns WHERE chat_id = ? AND user_id = ? ORDER BY created_at DESC",
            (chat_id, user_id)
        ) as cursor:
            rows = await cursor.fetchall()
            return [dict(r) for r in rows]


async def remove_warn(chat_id: int, user_id: int) -> bool:
    async with aiosqlite.connect(DATABASE_PATH) as db:
        async with db.execute(
            "SELECT id FROM warns WHERE chat_id = ? AND user_id = ? ORDER BY created_at DESC LIMIT 1",
            (chat_id, user_id)
        ) as cursor:
            row = await cursor.fetchone()
            if not row:
                return False
            await db.execute("DELETE FROM warns WHERE id = ?", (row[0],))
            await db.commit()
            return True


async def clear_warns(chat_id: int, user_id: int):
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute(
            "DELETE FROM warns WHERE chat_id = ? AND user_id = ?",
            (chat_id, user_id)
        )
        await db.commit()
