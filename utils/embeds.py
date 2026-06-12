from __future__ import annotations

import discord


def sentinel_embed(title: str, description: str = "") -> discord.Embed:
    return discord.Embed(title=title, description=description, color=discord.Color.dark_blue())


def error_embed(description: str) -> discord.Embed:
    return discord.Embed(title="Error", description=description, color=discord.Color.red())


def success_embed(description: str) -> discord.Embed:
    return discord.Embed(title="Success", description=description, color=discord.Color.green())
