from __future__ import annotations

import discord
from discord.ext import commands

from services.ticket_service import TicketService
from utils.embeds import error_embed


class Tickets(commands.Cog):
    def __init__(self, bot: commands.Bot, ticket_service: TicketService) -> None:
        self.bot = bot
        self.ticket_service = ticket_service

    @commands.command(name="ticket")
    @commands.guild_only()
    async def ticket(self, ctx: commands.Context) -> None:
        channel = await self.ticket_service.create_ticket(ctx.author)
        if channel is None:
            await ctx.send(
                embed=error_embed("You already have an open ticket."),
                delete_after=5,
            )
            return
        await ctx.send(
            embed=discord.Embed(
                title="Ticket Created",
                description=f"Your ticket has been created: {channel.mention}",
                color=discord.Color.green(),
            ),
            delete_after=5,
        )

    @commands.command(name="close")
    @commands.guild_only()
    async def close(self, ctx: commands.Context) -> None:
        success = await self.ticket_service.close_ticket(ctx.channel)
        if not success:
            await ctx.send(
                embed=error_embed("This is not a ticket channel."),
                delete_after=5,
            )


async def setup(bot: commands.Bot) -> None:
    ticket_service = TicketService(bot.db)
    await bot.add_cog(Tickets(bot, ticket_service))
