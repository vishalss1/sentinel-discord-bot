from __future__ import annotations

import logging
import time

import discord

from services.database import DatabaseService

logger = logging.getLogger("sentinel.xp")

XP_PER_MESSAGE = 15
XP_COOLDOWN = 60.0
XP_BASE_THRESHOLD = 100
XP_SCALE_FACTOR = 1.5


class XPService:
    def __init__(self, db: DatabaseService) -> None:
        self.db = db

    @staticmethod
    def xp_for_level(level: int) -> int:
        return int(XP_BASE_THRESHOLD * (XP_SCALE_FACTOR ** (level - 1)))

    async def handle_message(self, message: discord.Message) -> None:
        if message.author.bot:
            return

        user_id = message.author.id
        guild_id = message.guild.id
        now = time.time()

        user = self.db.get_user(user_id, guild_id)
        if user and (now - user["last_xp_time"]) < XP_COOLDOWN:
            return

        xp = (user["xp"] if user else 0) + XP_PER_MESSAGE
        level = user["level"] if user else 1
        last_xp = user["last_xp_time"] if user else 0
        new_level = level

        while xp >= self.xp_for_level(new_level):
            xp -= self.xp_for_level(new_level)
            new_level += 1

        self.db.upsert_user(user_id, guild_id, xp, new_level, now)

        if new_level > level:
            await self.announce_level_up(message.author, message.guild, new_level)

    async def announce_level_up(self, member: discord.Member, guild: discord.Guild, level: int) -> None:
        channel = guild.system_channel or next(
            (ch for ch in guild.text_channels if ch.permissions_for(guild.me).send_messages), None
        )
        if not channel:
            return

        embed = discord.Embed(
            title="Level Up!",
            description=f"{member.mention} reached **level {level}**!",
            color=discord.Color.dark_blue(),
        )
        embed.set_footer(text="Sentinel Leveling System")
        await channel.send(embed=embed)
