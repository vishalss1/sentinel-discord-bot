from __future__ import annotations

import logging

import discord
from discord.ext import commands

from config import Config
from utils.embeds import sentinel_embed

logger = logging.getLogger("sentinel.welcome")


class Welcome(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member) -> None:
        channel_id = Config.WELCOME_CHANNEL_ID or member.guild.system_channel_id
        channel = member.guild.get_channel(channel_id) if channel_id else None
        if not channel or not isinstance(channel, discord.TextChannel):
            return

        e = sentinel_embed(
            "Welcome!",
            f"Welcome to **{member.guild.name}**, {member.mention}! We're glad to have you.",
        )
        e.set_thumbnail(url=member.display_avatar.url)
        e.set_footer(text=f"Member #{member.guild.member_count}")
        await channel.send(embed=e)
        logger.info("Welcome message sent for %s", member)

    @commands.Cog.listener()
    async def on_member_remove(self, member: discord.Member) -> None:
        channel_id = Config.WELCOME_CHANNEL_ID or member.guild.system_channel_id
        channel = member.guild.get_channel(channel_id) if channel_id else None
        if not channel or not isinstance(channel, discord.TextChannel):
            return

        e = sentinel_embed(
            "Goodbye!",
            f"{member.mention} has left **{member.guild.name}**.",
        )
        e.set_thumbnail(url=member.display_avatar.url)
        e.set_footer(text=f"Member #{member.guild.member_count}")
        await channel.send(embed=e)
        logger.info("Goodbye message sent for %s", member)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Welcome(bot))
