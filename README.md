# Sentinel

A production-quality Discord moderation and utility bot built with Python and discord.py.

<p align="center">
  <img src="assets/sentinel_banner.png" width="60%">
</p>

<table>
<tr>

<td>

## ✨ Features

- **Moderation** — kick, ban, unban, mute, unmute, purge
- **Utility** — ping, help, userinfo, serverinfo, avatar
- **Welcome System** — configurable join/leave messages
- **Leveling** — XP gain, rank, leaderboard
- **Ticket System** — private support channels with auto-cleanup
- **Logging** — message edits, deletions, joins, leaves, moderation actions
- **Fun** — 8ball, coinflip, meme

</td>

<td width="180" align="center">

<img src="assets/sentinel_pfp.png" width="120">

</td>

</tr>
</table>

---

## Setup

1. Copy `.env.example` to `.env` and fill in your values:

```env
DISCORD_TOKEN=your_bot_token_here
COMMAND_PREFIX=$
WELCOME_CHANNEL_ID=
LOG_CHANNEL_ID=
TICKET_CATEGORY_ID=
````

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Run the bot:

```bash
python bot.py
```

### Privileged Intents

Enable these under **Bot > Privileged Gateway Intents**:

* Server Members Intent
* Message Content Intent

---

## Project Structure

```text
sentinel-discord-bot/
├── bot.py
├── config.py
├── requirements.txt
├── .env.example
├── database.db
├── cogs/
├── services/
├── utils/
└── logs/
```

---

## Commands

All commands use the configured prefix (`$` by default).

| Command        | Description             |
| -------------- | ----------------------- |
| `$ping`        | Bot latency             |
| `$help`        | Command list            |
| `$userinfo`    | User details            |
| `$serverinfo`  | Server details          |
| `$avatar`      | User avatar             |
| `$kick`        | Kick a member           |
| `$ban`         | Ban a member            |
| `$unban`       | Unban a user            |
| `$mute`        | Mute a member           |
| `$unmute`      | Unmute a member         |
| `$purge`       | Bulk delete messages    |
| `$rank`        | Your XP and level       |
| `$leaderboard` | Top members by XP       |
| `$ticket`      | Create a support ticket |
| `$close`       | Close current ticket    |
| `$8ball`       | Ask the magic 8-ball    |
| `$coinflip`    | Flip a coin             |
| `$meme`        | Random meme             |

---

<p align="center">
  <img src="assets/sentinel_pfp.png" width="40">
</p>

<p align="center">
  <sub><i>Watching over the server 🛡️</i></sub>
</p>