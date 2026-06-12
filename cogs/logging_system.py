from __future__ import annotations

import logging
from datetime import datetime

import discord
from discord.ext import commands

from config import Config
from utils.embeds import sentinel_embed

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

    @commands.Cog.listener()
    async def on_message_delete(self, message: discord.Message) -> None:
        if message.author.bot or not message.guild:
            return
        channel = await self._get_log_channel(message.guild)
        if not channel:
            return
        e = sentinel_embed(
            "Message Deleted",
            f"**Author:** {message.author} ({message.author.id})\n**Channel:** {message.channel.mention}\n**Content:** {message.content or 'N/A'}",
        )
        await channel.send(embed=e)

    @commands.Cog.listener()
    async def on_message_edit(self, before: discord.Message, after: discord.Message) -> None:
        if before.author.bot or not before.guild or before.content == after.content:
            return
        channel = await self._get_log_channel(before.guild)
        if not channel:
            return
        e = sentinel_embed(
            "Message Edited",
            f"**Author:** {before.author} ({before.author.id})\n**Channel:** {before.channel.mention}\n**Before:** {before.content or 'N/A'}\n**After:** {after.content or 'N/A'}",
        )
        await channel.send(embed=e)

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member) -> None:
        channel = await self._get_log_channel(member.guild)
        if not channel:
            return
        e = sentinel_embed(
            "Member Joined",
            f"{member.mention} ({member} | {member.id})\nCreated: {discord.utils.format_dt(member.created_at, style='R')}",
        )
        e.set_thumbnail(url=member.display_avatar.url)
        await channel.send(embed=e)

    @commands.Cog.listener()
    async def on_member_remove(self, member: discord.Member) -> None:
        channel = await self._get_log_channel(member.guild)
        if not channel:
            return
        e = sentinel_embed(
            "Member Left",
            f"{member.mention} ({member} | {member.id})\nJoined: {discord.utils.format_dt(member.joined_at, style='R') if member.joined_at else 'Unknown'}",
        )
        e.set_thumbnail(url=member.display_avatar.url)
        await channel.send(embed=e)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(LoggingSystem(bot))
