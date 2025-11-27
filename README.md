# Nixplay Discord Bridge Bot

A Discord bot that automatically uploads images to Nixplay digital frames by sending them via SMTP email. Perfect for sharing memories from Discord directly to your Nixplay frames!

## Features

- 🎯 **Emoji Reaction Trigger**: React to any message with a configured emoji to upload its images
- 📢 **Channel Monitoring**: Automatically upload images from messages in specified channels
- ✅ **Upload Confirmation**: Bot reacts with a confirmation emoji when upload succeeds
- 📸 **Multiple Image Support**: Handles multiple images from a single message
- 🔒 **Secure Configuration**: Keep your credentials safe in a local config file

## Prerequisites

- Python 3.8 or higher
- A Discord bot token ([How to create a bot](https://discord.com/developers/applications))
- SMTP email credentials (Gmail, Outlook, etc.)
- Your Nixplay email address (found in your Nixplay frame settings)

## Installation

> 🚀 **TL;DR?** See [QUICKSTART.md](QUICKSTART.md) for a condensed setup guide.

1. **Clone or download this repository**

2. **Create a virtual environment (recommended)**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # On Linux/Mac
   # or
   .venv\Scripts\activate  # On Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure the bot**
   ```bash
   cp config.example.json config.json
   ```
   
   Edit `config.json` with your details:
   ```json
   {
     "discord_token": "YOUR_DISCORD_BOT_TOKEN",
     "smtp": {
       "host": "smtp.gmail.com",
       "port": 587,
       "username": "your-email@gmail.com",
       "password": "your-app-password",
       "from_email": "your-email@gmail.com",
       "to_email": "your-nixplay-email@nixplayemail.com"
     },
     "trigger_emoji": "📸",
     "confirm_emoji": "✅",
     "monitored_channels": [
       123456789012345678
     ]
   }
   ```

## Configuration Guide

### Discord Bot Token

1. Go to [Discord Developer Portal](https://discord.com/developers/applications)
2. Create a new application
3. Go to the "Bot" section and create a bot
4. Copy the token and paste it in `discord_token`
5. Enable these Privileged Gateway Intents:
   - Message Content Intent
   - Server Members Intent (optional)

### Invite the Bot to Your Server

Use this URL (replace `YOUR_CLIENT_ID` with your application's client ID):
```
https://discord.com/api/oauth2/authorize?client_id=YOUR_CLIENT_ID&permissions=274877975552&scope=bot
```

Required permissions:
- Read Messages/View Channels
- Send Messages
- Add Reactions
- Read Message History
- Attach Files

### SMTP Configuration

#### For Gmail:
1. Enable 2-Factor Authentication on your Google account
2. Generate an [App Password](https://myaccount.google.com/apppasswords)
3. Use these settings:
   - Host: `smtp.gmail.com`
   - Port: `587`
   - Username: Your Gmail address
   - Password: The app password (not your regular password)

#### For Outlook/Hotmail:
- Host: `smtp-mail.outlook.com`
- Port: `587`
- Username: Your Outlook email
- Password: Your Outlook password

### Nixplay Email Address

1. Open your Nixplay app or web interface
2. Go to your frame settings
3. Find the unique email address assigned to your frame
4. It typically looks like: `frame-xxxxx@nixplayemail.com`
5. Use this as the `to_email` in your config

### Channel IDs

To get a Discord channel ID:
1. Enable Developer Mode in Discord (Settings → Advanced → Developer Mode)
2. Right-click on a channel and select "Copy ID"
3. Add the ID to the `monitored_channels` array

### Emojis

- `trigger_emoji`: The emoji users react with to trigger an upload
- `confirm_emoji`: The emoji the bot uses to confirm successful uploads

You can use Unicode emojis (📸, ✅) or custom Discord emojis.

## Usage

### Start the bot:
```bash
uv run bot.py
```

Or activate the virtual environment first:
```bash
source .venv/bin/activate  # On Linux/Mac
# or .venv\Scripts\activate on Windows
python bot.py
```

### Method 1: Emoji Reaction
1. Find a message with images
2. React to it with your configured trigger emoji (default: 📸)
3. The bot will download and upload the images
4. The bot will react with the confirm emoji (default: ✅) when done

### Method 2: Monitored Channels
1. Configure channel IDs in `monitored_channels`
2. Post any message with images in those channels
3. The bot automatically processes and uploads the images
4. The bot reacts with the confirm emoji when done

## Supported Image Formats

- JPEG/JPG
- PNG
- GIF
- BMP
- WebP

## Logging

The bot creates a `bot.log` file with detailed logging information. Check this file if you encounter issues.

## Troubleshooting

### Bot doesn't respond to reactions
- Ensure the bot has the "Read Message History" and "Add Reactions" permissions
- Check that Message Content Intent is enabled in the Discord Developer Portal

### SMTP errors
- Verify your email credentials are correct
- For Gmail, make sure you're using an App Password, not your regular password
- Check that your email provider allows SMTP access
- Some providers require "less secure app access" to be enabled

### Bot can't see messages
- Ensure Message Content Intent is enabled
- Verify the bot has access to the channels

### Images not uploading
- Check the bot.log file for detailed error messages
- Verify your Nixplay email address is correct
- Ensure images are in supported formats

## Security Notes

- Never commit `config.json` to version control (it's in .gitignore)
- Keep your Discord token and email credentials secure
- Use app-specific passwords when possible
- Regularly rotate your credentials

## License

MIT License - feel free to modify and use as needed!

## Contributing

Issues and pull requests are welcome!

