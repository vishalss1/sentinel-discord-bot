from __future__ import annotations

import discord


NEUTRAL = discord.Color.from_str("#2b2d31")
SUCCESS = discord.Color.from_str("#248046")
ERROR = discord.Color.from_str("#da373c")
WARN = discord.Color.from_str("#f0b232")


def card(title: str = "", description: str = "") -> discord.Embed:
    return discord.Embed(title=title, description=description, color=NEUTRAL)


def error_card(description: str) -> discord.Embed:
    return discord.Embed(description=description, color=ERROR)


def success_card(description: str) -> discord.Embed:
    return discord.Embed(description=description, color=SUCCESS)
