from __future__ import annotations

import logging

import discord
from discord.ext import commands

from utils.embeds import card, error_card, success_card
from utils.permissions import is_moderator

logger = logging.getLogger("sentinel.moderation")


class Moderation(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    async def cog_check(self, ctx: commands.Context) -> bool:
        if not is_moderator(ctx):
            await ctx.send(embed=error_card("You do not have permission to use this command."))
            return False
        if not ctx.guild:
            return False
        return True

    def _log_action(self, action: str, target: discord.User | discord.Member, moderator: discord.Member, reason: str) -> None:
        logger.info(
            "%s | Target: %s (%s) | Moderator: %s (%s) | Reason: %s",
            action, target, target.id, moderator, moderator.id, reason,
        )

    @commands.command(name="kick")
    @commands.has_permissions(kick_members=True)
    async def kick(self, ctx: commands.Context, member: discord.Member, *, reason: str = "No reason provided") -> None:
        if member == ctx.author:
            await ctx.send(embed=error_card("You cannot kick yourself."))
            return
        await member.kick(reason=reason)
        lines = [
            f"{member.mention} has been kicked.",
            "",
            f"**Reason** {reason}",
        ]
        await ctx.send(embed=success_card("\n".join(lines)))
        self._log_action("KICK", member, ctx.author, reason)

    @commands.command(name="ban")
    @commands.has_permissions(ban_members=True)
    async def ban(self, ctx: commands.Context, member: discord.Member, *, reason: str = "No reason provided") -> None:
        if member == ctx.author:
            await ctx.send(embed=error_card("You cannot ban yourself."))
            return
        await member.ban(reason=reason)
        lines = [
            f"{member.mention} has been banned.",
            "",
            f"**Reason** {reason}",
        ]
        await ctx.send(embed=success_card("\n".join(lines)))
        self._log_action("BAN", member, ctx.author, reason)

    @commands.command(name="unban")
    @commands.has_permissions(ban_members=True)
    async def unban(self, ctx: commands.Context, user_id: int) -> None:
        try:
            user = discord.Object(id=user_id)
            await ctx.guild.unban(user)
        except discord.NotFound:
            await ctx.send(embed=error_card("User not found or not banned."))
            return
        await ctx.send(embed=success_card(f"<@{user_id}> has been unbanned."))
        logger.info("UNBAN | Target: %s | Moderator: %s", user_id, ctx.author)

    @commands.command(name="mute")
    @commands.has_permissions(manage_roles=True)
    async def mute(self, ctx: commands.Context, member: discord.Member, *, reason: str = "No reason provided") -> None:
        muted_role = discord.utils.get(ctx.guild.roles, name="Muted")
        if not muted_role:
            muted_role = await ctx.guild.create_role(name="Muted")
            for channel in ctx.guild.channels:
                await channel.set_permissions(muted_role, send_messages=False)
        await member.add_roles(muted_role, reason=reason)
        lines = [
            f"{member.mention} has been muted.",
            "",
            f"**Reason** {reason}",
        ]
        await ctx.send(embed=success_card("\n".join(lines)))
        self._log_action("MUTE", member, ctx.author, reason)

    @commands.command(name="unmute")
    @commands.has_permissions(manage_roles=True)
    async def unmute(self, ctx: commands.Context, member: discord.Member) -> None:
        muted_role = discord.utils.get(ctx.guild.roles, name="Muted")
        if not muted_role or muted_role not in member.roles:
            await ctx.send(embed=error_card(f"{member.mention} is not muted."))
            return
        await member.remove_roles(muted_role)
        await ctx.send(embed=success_card(f"{member.mention} has been unmuted."))
        logger.info("UNMUTE | Target: %s | Moderator: %s", member, ctx.author)

    @commands.command(name="purge")
    @commands.has_permissions(manage_messages=True)
    async def purge(self, ctx: commands.Context, amount: int) -> None:
        if amount < 1 or amount > 100:
            await ctx.send(embed=error_card("Amount must be between 1 and 100."))
            return
        deleted = await ctx.channel.purge(limit=amount + 1)
        count = len(deleted) - 1
        await ctx.send(embed=success_card(f"Deleted **{count}** message(s)."), delete_after=3)
        logger.info("PURGE | Channel: %s | Count: %s | Moderator: %s", ctx.channel.name, count, ctx.author)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Moderation(bot))
