from __future__ import annotations

import discord


class AvatarButton(discord.ui.View):
    def __init__(self, url: str) -> None:
        super().__init__()
        self.add_item(discord.ui.Button(label="Open Avatar", url=url))
