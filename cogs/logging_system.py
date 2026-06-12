from __future__ import annotations

import logging

import discord
from discord.ext import commands

from config import Config
from utils.embeds import card

logger = logging.getLogger("sentinel.logging")


class LoggingSystem(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    async def _get_log_channel(self, guild: discord.Guild) -> discord.TextChannel | None:
        channel_id = Config.LOG_CHANNEL_ID
        if not channel_id:
            return None
        channel = guild.get_channel(channel_id)
        return channel if isinstance(channel, discord.TextChannel) else None

    def _build(self, title: str, lines: list[str]) -> discord.Embed:
        return card(title, "\n".join(lines))

    @commands.Cog.listener()
    async def on_message_delete(self, message: discord.Message) -> None:
        if message.author.bot or not message.guild:
            return
        channel = await self._get_log_channel(message.guild)
        if not channel:
            return
        lines = [
            f"## Author",
            f"{message.author} (`{message.author.id}`)",
            "",
            f"## Channel",
            f"{message.channel.mention}",
            "",
            f"## Content",
            f"```{message.content or 'N/A'}```",
        ]
        await channel.send(embed=self._build("Message Deleted", lines))

    @commands.Cog.listener()
    async def on_message_edit(self, before: discord.Message, after: discord.Message) -> None:
        if before.author.bot or not before.guild or before.content == after.content:
            return
        channel = await self._get_log_channel(before.guild)
        if not channel:
            return
        lines = [
            f"## Author",
            f"{before.author} (`{before.author.id}`)",
            "",
            f"## Channel",
            f"{before.channel.mention}",
            "",
            f"## Before",
            f"```{before.content or 'N/A'}```",
            "",
            f"## After",
            f"```{after.content or 'N/A'}```",
        ]
        await channel.send(embed=self._build("Message Edited", lines))

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member) -> None:
        channel = await self._get_log_channel(member.guild)
        if not channel:
            return
        lines = [
            f"{member.mention} (`{member.id}`)",
            "",
            f"## Account Created",
            f"{discord.utils.format_dt(member.created_at, style='D')}",
        ]
        e = self._build("Member Joined", lines)
        e.set_thumbnail(url=member.display_avatar.url)
        await channel.send(embed=e)

    @commands.Cog.listener()
    async def on_member_remove(self, member: discord.Member) -> None:
        channel = await self._get_log_channel(member.guild)
        if not channel:
            return
        lines = [
            f"{member.mention} (`{member.id}`)",
            "",
            f"## Joined Server",
            f"{discord.utils.format_dt(member.joined_at, style='D') if member.joined_at else 'Unknown'}",
        ]
        e = self._build("Member Left", lines)
        e.set_thumbnail(url=member.display_avatar.url)
        await channel.send(embed=e)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(LoggingSystem(bot))
