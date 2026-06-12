from __future__ import annotations

import logging

import discord

from config import Config
from services.database import DatabaseService

logger = logging.getLogger("sentinel.tickets")

TICKET_MOD_ROLE = discord.PermissionOverwrite(
    read_messages=True, send_messages=True, manage_messages=True, attach_files=True, embed_links=True
)
TICKET_USER_PERMS = discord.PermissionOverwrite(
    read_messages=True, send_messages=True, attach_files=True, embed_links=True
)
TICKET_EVERYONE_PERMS = discord.PermissionOverwrite(read_messages=False)


class TicketService:
    def __init__(self, db: DatabaseService) -> None:
        self.db = db

    async def create_ticket(self, member: discord.Member) -> discord.TextChannel | None:
        guild = member.guild
        existing = self.db.get_open_ticket(member.id, guild.id)
        if existing:
            return None

        category_id = Config.TICKET_CATEGORY_ID
        category = guild.get_channel(category_id) if category_id else None
        if isinstance(category, discord.CategoryChannel):
            category = category
        else:
            category = None

        overwrites = {
            guild.default_role: TICKET_EVERYONE_PERMS,
            member: TICKET_USER_PERMS,
            guild.me: TICKET_MOD_ROLE,
        }

        for role in guild.roles:
            if role.permissions.administrator or role.permissions.manage_guild:
                overwrites[role] = TICKET_MOD_ROLE

        channel = await guild.create_text_channel(
            f"ticket-{member.name.lower().replace(' ', '-')}",
            category=category,
            overwrites=overwrites,
            topic=f"Support ticket for {member} ({member.id})",
        )

        self.db.create_ticket(channel.id, member.id, guild.id)

        embed = discord.Embed(
            title="Ticket Created",
            description=f"Welcome {member.mention}! A moderator will be with you shortly.\nType your issue here.",
            color=discord.Color.dark_blue(),
        )
        embed.set_footer(text=f"Type {Config.PREFIX}close to close this ticket")
        await channel.send(content=member.mention, embed=embed)
        logger.info("Ticket created for %s in channel %s", member, channel.id)
        return channel

    async def close_ticket(self, channel: discord.TextChannel) -> bool:
        ticket = self.db.get_ticket_by_channel(channel.id)
        if not ticket:
            return False

        self.db.close_ticket(channel.id)

        confirm_embed = discord.Embed(
            title="Ticket Closed",
            description="This ticket will be deleted in 5 seconds.",
            color=discord.Color.red(),
        )
        await channel.send(embed=confirm_embed)
        await channel.delete(delay=5)
        logger.info("Ticket %s closed and will be deleted", channel.id)
        return True
