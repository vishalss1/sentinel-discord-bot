from __future__ import annotations

import discord
from discord.ext import commands

from services.xp_service import XPService
from utils.embeds import sentinel_embed, error_embed


class Leveling(commands.Cog):
    def __init__(self, bot: commands.Bot, xp_service: XPService) -> None:
        self.bot = bot
        self.xp_service = xp_service

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message) -> None:
        if message.author.bot or not message.guild:
            return
        await self.xp_service.handle_message(message)

    @commands.command(name="rank")
    async def rank(self, ctx: commands.Context, member: discord.Member | None = None) -> None:
        member = member or ctx.author
        user = self.xp_service.db.get_user(member.id, ctx.guild.id)
        if not user:
            await ctx.send(embed=error_embed(f"{member.mention} has no XP yet."))
            return

        rank = self.xp_service.db.get_rank(member.id, ctx.guild.id) or 0
        total_xp = user["xp"]
        current_level = user["level"]
        xp_for_next = self.xp_service.xp_for_level(current_level + 1)
        xp_in_level = self.xp_service.xp_for_level(current_level)

        e = sentinel_embed(f"Rank — {member.display_name}")
        e.set_thumbnail(url=member.display_avatar.url)
        e.add_field(name="Level", value=str(current_level), inline=True)
        e.add_field(name="Rank", value=f"#{rank}", inline=True)
        e.add_field(
            name="XP",
            value=f"{total_xp} / {xp_for_next + total_xp}",
            inline=False,
        )
        e.add_field(
            name="Progress",
            value=f"{total_xp - xp_in_level} / {xp_for_next - xp_in_level} XP to next level",
            inline=False,
        )
        await ctx.send(embed=e)

    @commands.command(name="leaderboard")
    async def leaderboard(self, ctx: commands.Context) -> None:
        rows = self.xp_service.db.get_leaderboard(ctx.guild.id, limit=10)
        if not rows:
            await ctx.send(embed=error_embed("No data on the leaderboard yet."))
            return

        e = sentinel_embed("Leaderboard", f"Top members in **{ctx.guild.name}**")
        lines = []
        for i, row in enumerate(rows, 1):
            member = ctx.guild.get_member(row["user_id"])
            name = member.display_name if member else f"Unknown ({row['user_id']})"
            lines.append(f"**#{i}** {name} — Level {row['level']} ({row['xp']} XP)")

        e.description = "\n".join(lines)
        await ctx.send(embed=e)


async def setup(bot: commands.Bot) -> None:
    xp_service = XPService(bot.db)
    await bot.add_cog(Leveling(bot, xp_service))
