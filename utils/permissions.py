from __future__ import annotations

import discord
from discord.ext import commands


def is_moderator(ctx: commands.Context) -> bool:
    if ctx.author.guild_permissions.administrator:
        return True
    if ctx.author.guild_permissions.manage_messages:
        return True
    if ctx.author.guild_permissions.kick_members:
        return True
    if ctx.author.guild_permissions.ban_members:
        return True
    return False
