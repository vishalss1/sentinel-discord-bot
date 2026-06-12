from __future__ import annotations

import time

import discord
from discord.ext import commands

from config import Config
from utils.embeds import sentinel_embed as embed


class Utility(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot
        self.start_time = time.time()

    @commands.command(name="ping")
    async def ping(self, ctx: commands.Context) -> None:
        latency = round(self.bot.latency * 1000)
        e = embed("Pong!", f"Latency: **{latency}ms**")
        await ctx.send(embed=e)

    @commands.command(name="help")
    async def help_command(self, ctx: commands.Context) -> None:
        e = embed("Sentinel Help", f"Prefix: `{Config.PREFIX}`")
        e.add_field(
            name="Utility",
            value=f"`{Config.PREFIX}ping`, `{Config.PREFIX}userinfo`, `{Config.PREFIX}serverinfo`, `{Config.PREFIX}avatar`",
            inline=False,
        )
        e.add_field(
            name="Moderation",
            value=f"`{Config.PREFIX}kick`, `{Config.PREFIX}ban`, `{Config.PREFIX}unban`, `{Config.PREFIX}mute`, `{Config.PREFIX}unmute`, `{Config.PREFIX}purge`",
            inline=False,
        )
        e.add_field(
            name="Leveling",
            value=f"`{Config.PREFIX}rank`, `{Config.PREFIX}leaderboard`",
            inline=False,
        )
        e.add_field(
            name="Tickets",
            value=f"`{Config.PREFIX}ticket`, `{Config.PREFIX}close`",
            inline=False,
        )
        e.add_field(
            name="Fun",
            value=f"`{Config.PREFIX}8ball`, `{Config.PREFIX}coinflip`, `{Config.PREFIX}meme`",
            inline=False,
        )
        await ctx.send(embed=e)

    @commands.command(name="userinfo")
    async def userinfo(self, ctx: commands.Context, member: discord.Member | None = None) -> None:
        member = member or ctx.author
        roles = ", ".join(r.mention for r in member.roles[1:]) or "None"
        e = embed(f"User Info — {member}")
        e.set_thumbnail(url=member.display_avatar.url)
        e.add_field(name="ID", value=member.id, inline=True)
        e.add_field(name="Joined", value=discord.utils.format_dt(member.joined_at, style="R"), inline=True)
        e.add_field(name="Created", value=discord.utils.format_dt(member.created_at, style="R"), inline=True)
        e.add_field(name="Roles", value=roles, inline=False)
        await ctx.send(embed=e)

    @commands.command(name="serverinfo")
    async def serverinfo(self, ctx: commands.Context) -> None:
        guild = ctx.guild
        e = embed(f"Server Info — {guild.name}")
        e.set_thumbnail(url=guild.icon.url if guild.icon else None)
        e.add_field(name="ID", value=guild.id, inline=True)
        e.add_field(name="Owner", value=guild.owner.mention, inline=True)
        e.add_field(name="Members", value=guild.member_count, inline=True)
        e.add_field(name="Channels", value=len(guild.channels), inline=True)
        e.add_field(name="Roles", value=len(guild.roles), inline=True)
        e.add_field(name="Boosts", value=guild.premium_subscription_count, inline=True)
        e.add_field(name="Created", value=discord.utils.format_dt(guild.created_at, style="R"), inline=False)
        await ctx.send(embed=e)

    @commands.command(name="avatar")
    async def avatar(self, ctx: commands.Context, member: discord.Member | None = None) -> None:
        member = member or ctx.author
        e = embed(f"{member.display_name}'s Avatar")
        e.set_image(url=member.display_avatar.url)
        await ctx.send(embed=e)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Utility(bot))
