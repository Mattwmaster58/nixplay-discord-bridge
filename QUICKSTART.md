# Quick Start Guide

## First Time Setup

1. **Install uv** (if not already installed):
   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

2. **Install dependencies**:
   ```bash
   uv sync
   ```

3. **Create your configuration**:
   ```bash
   cp config.example.json config.json
   ```

4. **Edit `config.json`** with your credentials:
   - Discord bot token
   - SMTP settings (Gmail, Outlook, etc.)
   - Nixplay email address
   - Trigger and confirm emojis
   - Channel IDs to monitor

## Running the Bot

```bash
uv run bot.py
```

## Configuration Example

```json
{
  "discord_token": "YOUR_DISCORD_BOT_TOKEN",
  "smtp": {
    "host": "smtp.gmail.com",
    "port": 587,
    "username": "your-email@gmail.com",
    "password": "your-app-password",
    "from_email": "your-email@gmail.com",
    "to_email": "your-frame@nixplayemail.com"
  },
  "trigger_emoji": "📸",
  "confirm_emoji": "✅",
  "monitored_channels": [123456789012345678]
}
```

## Getting Channel IDs

1. Enable Developer Mode in Discord (Settings → Advanced → Developer Mode)
2. Right-click on a channel → Copy ID
3. Add the ID to `monitored_channels` array

## Usage

- **React with 📸** to any message to upload its images
- **Post images** in monitored channels for automatic upload
- Bot confirms with ✅ when upload succeeds

See [README.md](README.md) for full documentation.

