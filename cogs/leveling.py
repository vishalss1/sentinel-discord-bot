from __future__ import annotations

import discord
from discord.ext import commands

from services.xp_service import XPService
from utils.embeds import card, error_card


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
            await ctx.send(embed=error_card(f"{member.mention} has no XP yet."))
            return

        rank = self.xp_service.db.get_rank(member.id, ctx.guild.id) or 0
        current_level = user["level"]
        total_xp = user["xp"]
        xp_in_level = self.xp_service.xp_for_level(current_level)
        xp_for_next = self.xp_service.xp_for_level(current_level + 1)
        xp_progress = total_xp - xp_in_level
        xp_needed = xp_for_next - xp_in_level
        pct = min(int((xp_progress / xp_needed) * 10), 10)
        bar = "█" * pct + "░" * (10 - pct)

        lines = [
            f"## Level",
            f"{current_level}",
            "",
            f"## Rank",
            f"#{rank}",
            "",
            f"## XP",
            f"{total_xp:,} / {xp_for_next:,}",
            "",
            f"{bar}",
        ]
        e = card(member.display_name, "\n".join(lines))
        e.set_thumbnail(url=member.display_avatar.url)
        await ctx.send(embed=e)

    @commands.command(name="leaderboard")
    async def leaderboard(self, ctx: commands.Context) -> None:
        rows = self.xp_service.db.get_leaderboard(ctx.guild.id, limit=10)
        if not rows:
            await ctx.send(embed=error_card("No data on the leaderboard yet."))
            return

        entries = []
        for i, row in enumerate(rows, 1):
            m = ctx.guild.get_member(row["user_id"])
            name = m.mention if m else f"*Unknown ({row['user_id']})*"
            entries.append(f"**#{i}** {name} — Level {row['level']} ({row['xp']:,} XP)")

        e = card(f"Leaderboard — {ctx.guild.name}", "\n".join(entries))
        await ctx.send(embed=e)


async def setup(bot: commands.Bot) -> None:
    xp_service = XPService(bot.db)
    await bot.add_cog(Leveling(bot, xp_service))
