from __future__ import annotations

import logging
import os
import sys
import threading
from pathlib import Path

import discord
from discord.ext import commands

from config import Config
from health_server import run as run_health_server
from services.database import DatabaseService

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(name)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(Config.LOG_DIR / "sentinel.log", encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)

logger = logging.getLogger("sentinel")


class SentinelBot(commands.Bot):
    def __init__(self) -> None:
        intents = discord.Intents.default()
        intents.message_content = True
        intents.members = True

        super().__init__(
            command_prefix=Config.PREFIX,
            intents=intents,
            help_command=None,
        )

        self.db = DatabaseService(Config.DATABASE_PATH)

    async def setup_hook(self) -> None:
        self.db.connect()
        self.db.initialize_tables()
        await self._load_cogs()

    async def _load_cogs(self) -> None:
        cogs_dir = Path("cogs")
        for path in cogs_dir.glob("*.py"):
            cog_name = path.stem
            try:
                await self.load_extension(f"cogs.{cog_name}")
                logger.info("Loaded cog: %s", cog_name)
            except Exception as e:
                logger.error("Failed to load cog %s: %s", cog_name, e)

    async def on_ready(self) -> None:
        activity = discord.Activity(
            type=discord.ActivityType.watching,
            name="over the server 🛡️",
        )
        await self.change_presence(activity=activity)
        logger.info("Sentinel is online as %s", self.user)

    async def close(self) -> None:
        self.db.close()
        await super().close()


def main() -> None:
    Config.LOG_DIR.mkdir(exist_ok=True)

    if not Config.TOKEN:
        logger.critical("DISCORD_TOKEN not set. Create a .env file from .env.example")
        sys.exit(1)

    thread = threading.Thread(target=run_health_server, daemon=True)
    thread.start()
    logger.info("Health server started on port %s", os.environ.get("PORT", "10000"))

    bot = SentinelBot()
    bot.run(Config.TOKEN, log_handler=None)


if __name__ == "__main__":
    main()
