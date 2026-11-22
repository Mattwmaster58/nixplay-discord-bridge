# Nixplay Discord Bridge

Quick and dirty Discord bot uploads images to Nixplay frames via SMTP 

**Features:** 
 - React with the `nixplay` emoji to queue an upload
 - Auto-queue images posted in monitored channels
 - 5-minute grace period: the bot reacts with the Nixplay logo and ❓
 - Click ❓ to cancel the upload and clear all reactions
 - After the grace period the upload runs automatically and confirms with `nixplay_confirm`

## Setup

**Install dependencies**
```bash
uv sync  
```

**Create Discord bot** - [Developer Portal](https://discord.com/developers/applications)
- New Application → Bot → Copy token
- **Enable MESSAGE CONTENT INTENT** (Bot settings)
- Invite: `https://discord.com/api/oauth2/authorize?client_id=YOUR_CLIENT_ID&permissions=73792&scope=bot`

**Configure**

Sample config is in config.example.json. `grace_period_seconds` (default `300`) and `prompt_emoji_name` (default `❓`) are optional.

**Run**
```bash
uv run bot.py
```


### Note on Channel IDs

Enable Developer Mode (Settings → Advanced → Developer Mode) → Right-click channel → Copy ID
