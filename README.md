# Nixplay Discord Bridge

Discord bot uploads images to Nixplay frames via SMTP email.

**Features:** React w/ emoji to upload • Auto-upload from channels • Duplicate detection

## Setup

**Install dependencies**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh  # Install uv
uv sync  # Install dependencies
```

**Create Discord bot** - [Developer Portal](https://discord.com/developers/applications)
- New Application → Bot → Copy token
- **Enable MESSAGE CONTENT INTENT** (Bot settings)
- Invite: `https://discord.com/api/oauth2/authorize?client_id=YOUR_CLIENT_ID&permissions=3072&scope=bot`

**Configure**
```bash
cp config.example.json config.json
# Edit with your details
```

Required config:
- `discord_token` - Bot token from Discord
- `smtp` - Gmail: `smtp.gmail.com:587` + [App Password](https://myaccount.google.com/apppasswords)
- `trigger_emoji_name` - Emoji name to trigger upload (e.g., `"camera"` for :camera:)
- `confirm_emoji_name` - Bot's confirmation emoji (e.g., `"white_check_mark"`)
- `monitored_channels` - Array of channel IDs (right-click channel → Copy ID)

**Run**
```bash
uv run bot.py
```

## Usage

**Method 1:** React to any message with trigger emoji → bot uploads images
**Method 2:** Post images in monitored channels → auto-upload

Bot confirms with confirm emoji when done. Duplicate uploads prevented via cache.

## Channel IDs

Enable Developer Mode (Settings → Advanced → Developer Mode) → Right-click channel → Copy ID

## SMTP Setup

**Gmail:**
1. Enable 2FA on Google account
2. Generate [App Password](https://myaccount.google.com/apppasswords)
3. Use: `smtp.gmail.com:587`, username = email, password = app password

**Nixplay Email:**
Find in Nixplay app/web → Frame settings → unique email like `frame-xxxxx@nixplayemail.com`

## Troubleshooting

**Bot doesn't see messages:** Enable MESSAGE CONTENT INTENT in Discord Developer Portal
**SMTP errors:** Use App Password (Gmail), verify credentials
**Emoji not working:** Use Discord emoji names without colons (e.g., `"camera"` not `":camera:"`)

## Security

- Never commit `config.json` (in .gitignore)
- Rotate tokens/passwords regularly
- Use app-specific passwords

