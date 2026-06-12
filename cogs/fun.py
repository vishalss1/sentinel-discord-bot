from __future__ import annotations

import random

import aiohttp
import discord
from discord.ext import commands

from config import Config
from utils.embeds import card


class Fun(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @commands.command(name="8ball")
    async def eight_ball(self, ctx: commands.Context, *, question: str | None = None) -> None:
        if not question:
            await ctx.send(embed=card("8Ball", f"Ask me a question. Example: `{Config.PREFIX}8ball Will I win?`"))
            return
        responses = [
            "It is certain.", "It is decidedly so.", "Without a doubt.",
            "Yes, definitely.", "You may rely on it.", "As I see it, yes.",
            "Most likely.", "Outlook good.", "Yes.", "Signs point to yes.",
            "Reply hazy, try again.", "Ask again later.", "Better not tell you now.",
            "Cannot predict now.", "Concentrate and ask again.",
            "Don't count on it.", "My reply is no.", "My sources say no.",
            "Outlook not so good.", "Very doubtful.",
        ]
        answer = random.choice(responses)
        lines = [
            f"**Question**",
            f"{question}",
            "",
            f"**Answer**",
            f"{answer}",
        ]
        await ctx.send(embed=card("8Ball", "\n".join(lines)))

    @commands.command(name="coinflip")
    async def coinflip(self, ctx: commands.Context) -> None:
        result = random.choice(["Heads", "Tails"])
        await ctx.send(embed=card("Coinflip", result))

    @commands.command(name="meme")
    async def meme(self, ctx: commands.Context) -> None:
        async with aiohttp.ClientSession() as session:
            async with session.get("https://meme-api.com/gimme") as resp:
                if resp.status != 200:
                    await ctx.send(embed=card("Meme", "Could not fetch a meme right now."))
                    return
                data = await resp.json()
                title = data.get("title", "No title")
                url = data.get("url", "")
                e = card(title)
                e.set_image(url=url)
                await ctx.send(embed=e)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Fun(bot))
