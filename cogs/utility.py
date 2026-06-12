from __future__ import annotations

import time

import discord
from discord.ext import commands

from config import Config
from utils.embeds import card
from utils.views import AvatarButton


class Utility(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot
        self.start_time = time.time()

    @commands.command(name="ping")
    async def ping(self, ctx: commands.Context) -> None:
        latency = round(self.bot.latency * 1000)
        e = card("Ping", f"**{latency}**ms")
        await ctx.send(embed=e)

    @commands.command(name="help")
    async def help_command(self, ctx: commands.Context) -> None:
        lines = [
            f"prefix `{Config.PREFIX}`",
            "",
            f"**Utility**  `{Config.PREFIX}ping` `{Config.PREFIX}userinfo` `{Config.PREFIX}serverinfo` `{Config.PREFIX}avatar`",
            "",
            f"**Moderation**  `{Config.PREFIX}kick` `{Config.PREFIX}ban` `{Config.PREFIX}unban` `{Config.PREFIX}mute` `{Config.PREFIX}unmute` `{Config.PREFIX}purge`",
            "",
            f"**Leveling**  `{Config.PREFIX}rank` `{Config.PREFIX}leaderboard`",
            "",
            f"**Tickets**  `{Config.PREFIX}ticket` `{Config.PREFIX}close`",
            "",
            f"**Fun**  `{Config.PREFIX}8ball` `{Config.PREFIX}coinflip` `{Config.PREFIX}meme`",
        ]
        e = card("Commands", "\n".join(lines))
        await ctx.send(embed=e)

    @commands.command(name="userinfo")
    async def userinfo(self, ctx: commands.Context, member: discord.Member | None = None) -> None:
        member = member or ctx.author
        roles = " ".join(r.mention for r in member.roles[1:]) or "*No roles*"
        lines = [
            f"## ID",
            f"{member.id}",
            "",
            f"## Name",
            f"{member.mention}",
            "",
            f"## Joined Discord",
            f"{discord.utils.format_dt(member.created_at, style='D')}",
            "",
            f"## Joined Server",
            f"{discord.utils.format_dt(member.joined_at, style='D')}" if member.joined_at else "*Unknown*",
            "",
            f"## Roles",
            f"{roles}",
        ]
        e = card(description="\n".join(lines))
        e.set_thumbnail(url=member.display_avatar.url)
        await ctx.send(embed=e)

    @commands.command(name="serverinfo")
    async def serverinfo(self, ctx: commands.Context) -> None:
        guild = ctx.guild
        lines = [
            f"## ID",
            f"{guild.id}",
            "",
            f"## Owner",
            f"{guild.owner.mention}",
            "",
            f"## Members",
            f"{guild.member_count}",
            "",
            f"## Channels",
            f"{len(guild.channels)}",
            "",
            f"## Roles",
            f"{len(guild.roles)}",
            "",
            f"## Boosts",
            f"{guild.premium_subscription_count}",
            "",
            f"## Created",
            f"{discord.utils.format_dt(guild.created_at, style='D')}",
        ]
        e = card(guild.name, "\n".join(lines))
        if guild.icon:
            e.set_thumbnail(url=guild.icon.url)
        await ctx.send(embed=e)

    @commands.command(name="avatar")
    async def avatar(self, ctx: commands.Context, member: discord.Member | None = None) -> None:
        member = member or ctx.author
        url = member.display_avatar.url
        e = card(f"{member.display_name}'s Avatar")
        e.set_image(url=url)
        await ctx.send(embed=e, view=AvatarButton(url))


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Utility(bot))
