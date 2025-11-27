# Nixplay Discord Bridge

Quick and dirty Discord bot uploads images to Nixplay frames via SMTP 

**Features:** 
 - React with emoji to upload
 - Auto-upload from channels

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

Sample config is in config.example.json. Every field is required.

**Run**
```bash
uv run bot.py
```


### Note on Channel IDs

Enable Developer Mode (Settings → Advanced → Developer Mode) → Right-click channel → Copy ID
