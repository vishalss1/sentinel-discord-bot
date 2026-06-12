from __future__ import annotations

import logging
import sqlite3
from pathlib import Path

logger = logging.getLogger("sentinel.database")


class DatabaseService:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.conn: sqlite3.Connection | None = None

    def connect(self) -> None:
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode=WAL")
        logger.info("Database connected at %s", self.db_path)

    def close(self) -> None:
        if self.conn:
            self.conn.close()
            logger.info("Database connection closed")

    def _execute(self, sql: str, params: tuple = ()) -> sqlite3.Cursor:
        if not self.conn:
            raise RuntimeError("Database not connected")
        return self.conn.execute(sql, params)

    def _fetchone(self, sql: str, params: tuple = ()) -> sqlite3.Row | None:
        return self._execute(sql, params).fetchone()

    def _fetchall(self, sql: str, params: tuple = ()) -> list[sqlite3.Row]:
        return self._execute(sql, params).fetchall()

    def initialize_tables(self) -> None:
        self._execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER NOT NULL,
                guild_id INTEGER NOT NULL,
                xp INTEGER DEFAULT 0,
                level INTEGER DEFAULT 1,
                last_xp_time REAL DEFAULT 0,
                PRIMARY KEY (user_id, guild_id)
            )
            """
        )
        self._migrate_users_table()
        self._execute(
            """
            CREATE TABLE IF NOT EXISTS tickets (
                ticket_id INTEGER PRIMARY KEY AUTOINCREMENT,
                channel_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                guild_id INTEGER NOT NULL,
                status TEXT DEFAULT 'open',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        self.conn.commit()
        logger.info("Database tables initialized")

    def _migrate_users_table(self) -> None:
        info = self._fetchall("PRAGMA table_info(users)")
        pk_cols = [row["name"] for row in info if row["pk"]]
        if pk_cols == ["user_id"]:
            self._execute("ALTER TABLE users RENAME TO users_old")
            self._execute(
                """
                CREATE TABLE users (
                    user_id INTEGER NOT NULL,
                    guild_id INTEGER NOT NULL,
                    xp INTEGER DEFAULT 0,
                    level INTEGER DEFAULT 1,
                    last_xp_time REAL DEFAULT 0,
                    PRIMARY KEY (user_id, guild_id)
                )
                """
            )
            self._execute(
                "INSERT INTO users (user_id, guild_id, xp, level, last_xp_time) "
                "SELECT user_id, guild_id, xp, level, last_xp_time FROM users_old"
            )
            self._execute("DROP TABLE users_old")
            logger.info("Migrated users table to composite primary key")

    # ---- User / XP methods ----

    def get_user(self, user_id: int, guild_id: int) -> sqlite3.Row | None:
        return self._fetchone(
            "SELECT * FROM users WHERE user_id = ? AND guild_id = ?",
            (user_id, guild_id),
        )

    def upsert_user(
        self, user_id: int, guild_id: int, xp: int = 0, level: int = 1, last_xp_time: float = 0
    ) -> None:
        self._execute(
            """
            INSERT INTO users (user_id, guild_id, xp, level, last_xp_time)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(user_id, guild_id)
            DO UPDATE SET xp=excluded.xp, level=excluded.level, last_xp_time=excluded.last_xp_time
            """,
            (user_id, guild_id, xp, level, last_xp_time),
        )
        self.conn.commit()

    def get_leaderboard(self, guild_id: int, limit: int = 10) -> list[sqlite3.Row]:
        return self._fetchall(
            "SELECT user_id, xp, level FROM users WHERE guild_id = ? ORDER BY xp DESC LIMIT ?",
            (guild_id, limit),
        )

    def get_rank(self, user_id: int, guild_id: int) -> int | None:
        row = self._fetchone(
            """
            SELECT rank FROM (
                SELECT user_id, RANK() OVER (ORDER BY xp DESC) AS rank
                FROM users WHERE guild_id = ?
            ) WHERE user_id = ?
            """,
            (guild_id, user_id),
        )
        return row["rank"] if row else None

    # ---- Ticket methods ----

    def create_ticket(self, channel_id: int, user_id: int, guild_id: int) -> int:
        self._execute(
            "INSERT INTO tickets (channel_id, user_id, guild_id) VALUES (?, ?, ?)",
            (channel_id, user_id, guild_id),
        )
        self.conn.commit()
        return self._execute("SELECT last_insert_rowid()").fetchone()[0]

    def get_open_ticket(self, user_id: int, guild_id: int) -> sqlite3.Row | None:
        return self._fetchone(
            "SELECT * FROM tickets WHERE user_id = ? AND guild_id = ? AND status = 'open'",
            (user_id, guild_id),
        )

    def get_ticket_by_channel(self, channel_id: int) -> sqlite3.Row | None:
        return self._fetchone(
            "SELECT * FROM tickets WHERE channel_id = ?", (channel_id,)
        )

    def close_ticket(self, channel_id: int) -> None:
        self._execute(
            "UPDATE tickets SET status = 'closed' WHERE channel_id = ?", (channel_id,)
        )
        self.conn.commit()
