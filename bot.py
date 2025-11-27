#!/usr/bin/env python3
"""
Nixplay Discord Bridge Bot

This bot monitors Discord messages and reactions, automatically uploading images
to Nixplay via SMTP when triggered.
"""

import asyncio
import json
import logging
import smtplib
import sys
from email.mime.image import MIMEImage
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
from typing import List, Optional

import aiohttp
import discord
from discord.ext import commands
from pydantic import BaseModel, Field

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger('nixplay-bridge')


class SMTPConfig(BaseModel):
    """SMTP configuration for sending emails to Nixplay"""
    host: str = Field(..., description="SMTP server host")
    port: int = Field(..., description="SMTP server port")
    username: str = Field(..., description="SMTP username")
    password: str = Field(..., description="SMTP password")
    from_email: str = Field(..., description="Email address to send from")
    to_email: str = Field(..., description="Nixplay email address to send to")


class Config(BaseModel):
    """Bot configuration with validation"""
    discord_token: str = Field(..., description="Discord bot token")
    smtp: SMTPConfig = Field(..., description="SMTP configuration")
    trigger_emoji: str = Field(..., description="Emoji to trigger image upload")
    confirm_emoji: str = Field(..., description="Emoji to confirm successful upload")
    monitored_channels: List[int] = Field(default_factory=list, description="List of channel IDs to monitor")
    
    @classmethod
    def from_file(cls, config_path: str = "config.json") -> "Config":
        """Load configuration from JSON file"""
        path = Path(config_path)
        
        if not path.exists():
            logger.error(f"Configuration file not found: {path}")
            logger.error("Please copy config.example.json to config.json and fill in your details")
            sys.exit(1)
        
        try:
            with open(path, 'r') as f:
                data = json.load(f)
            return cls(**data)
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in configuration file: {e}")
            sys.exit(1)
        except Exception as e:
            logger.error(f"Error loading configuration: {e}")
            sys.exit(1)


class ImageUploader:
    """Handles uploading images to Nixplay via SMTP"""
    
    def __init__(self, config: Config):
        self.config = config
        self.smtp_config = config.get('smtp')
    
    async def upload_images(self, images: List[tuple[bytes, str]]) -> bool:
        """
        Upload images to Nixplay via SMTP
        
        Args:
            images: List of tuples containing (image_data, filename)
        
        Returns:
            bool: True if successful, False otherwise
        """
        if not images:
            logger.warning("No images to upload")
            return False
        
        try:
            # Create multipart message
            msg = MIMEMultipart()
            msg['From'] = self.smtp_config['from_email']
            msg['To'] = self.smtp_config['to_email']
            msg['Subject'] = 'Discord Bot Upload'
            
            # Add text body
            body = f"Uploading {len(images)} image(s) from Discord"
            msg.attach(MIMEText(body, 'plain'))
            
            # Attach images
            for idx, (image_data, filename) in enumerate(images):
                # Determine image type from filename
                ext = filename.lower().split('.')[-1]
                maintype = 'image'
                
                # Map common extensions to MIME subtypes
                subtype_map = {
                    'jpg': 'jpeg',
                    'jpeg': 'jpeg',
                    'png': 'png',
                }
                subtype = subtype_map.get(ext, 'jpeg')
                
                image = MIMEImage(image_data, _subtype=subtype)
                image.add_header('Content-Disposition', 'attachment', filename=filename)
                msg.attach(image)
                
                logger.info(f"Attached image: {filename} ({len(image_data)} bytes)")
            
            # Send email via SMTP
            await self._send_email(msg)
            logger.info(f"Successfully uploaded {len(images)} image(s) to Nixplay")
            return True
            
        except Exception as e:
            logger.error(f"Failed to upload images: {e}", exc_info=True)
            return False
    
    async def _send_email(self, msg: MIMEMultipart):
        """Send email using SMTP (runs in thread pool to avoid blocking)"""
        def _send():
            with smtplib.SMTP(self.smtp_config.host, self.smtp_config.port) as server:
                server.starttls()
                server.login(self.smtp_config.username, self.smtp_config.password)
                server.send_message(msg)
        
        # Run in thread pool to avoid blocking the event loop
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, _send)


class NixplayBot(commands.Bot):
    """Discord bot for Nixplay image uploads"""
    
    def __init__(self, config: Config):
        # Set up intents
        intents = discord.Intents.default()
        intents.message_content = True
        intents.reactions = True
        intents.messages = True
        
        super().__init__(command_prefix='!', intents=intents)
        
        self.config = config
        self.uploader = ImageUploader(config)
        self.trigger_emoji = config.trigger_emoji
        self.confirm_emoji = config.confirm_emoji
        self.monitored_channels = set(config.monitored_channels)
        
        logger.info(f"Bot initialized with trigger emoji: {self.trigger_emoji}")
        logger.info(f"Confirm emoji: {self.confirm_emoji}")
        logger.info(f"Monitored channels: {self.monitored_channels}")
    
    async def setup_hook(self):
        """Called when the bot is starting up"""
        logger.info("Bot is starting up...")
    
    async def on_ready(self):
        """Called when the bot is ready"""
        logger.info(f'Logged in as {self.user} (ID: {self.user.id})')
        logger.info(f'Connected to {len(self.guilds)} guild(s)')
        logger.info('Bot is ready!')
    
    async def on_message(self, message: discord.Message):
        """Handle new messages in monitored channels"""
        # Ignore bot's own messages
        if message.author.bot:
            return
        
        # Check if message is in a monitored channel
        if message.channel.id in self.monitored_channels:
            logger.info(f"Message detected in monitored channel: {message.channel.name} ({message.channel.id})")
            await self.process_message_images(message)
        
        # Process commands
        await self.process_commands(message)
    
    async def on_reaction_add(self, reaction: discord.Reaction, user: discord.User):
        """Handle reaction additions"""
        # Ignore bot's own reactions
        if user.bot:
            return
        
        # Check if it's the trigger emoji
        emoji_str = str(reaction.emoji)
        if emoji_str == self.trigger_emoji:
            logger.info(f"Trigger emoji detected from {user.name} on message {reaction.message.id}")
            await self.process_message_images(reaction.message)
    
    async def process_message_images(self, message: discord.Message):
        """Process and upload images from a message"""
        try:
            images = await self.extract_images(message)
            
            if not images:
                logger.info(f"No images found in message {message.id}")
                return
            
            logger.info(f"Found {len(images)} image(s) in message {message.id}")
            
            # Upload images
            success = await self.uploader.upload_images(images)
            
            # Add confirmation reaction if successful
            if success:
                await message.add_reaction(self.confirm_emoji)
                logger.info(f"Added confirmation reaction to message {message.id}")
            else:
                logger.error(f"Failed to upload images from message {message.id}")
                # Optionally add an error reaction
                await message.add_reaction('❌')
        
        except discord.Forbidden:
            logger.error(f"Missing permissions to process message {message.id}")
        except Exception as e:
            logger.error(f"Error processing message {message.id}: {e}", exc_info=True)
    
    async def extract_images(self, message: discord.Message) -> List[tuple[bytes, str]]:
        """
        Extract all images from a message
        
        Returns:
            List of tuples containing (image_data, filename)
        """
        images = []
        
        # Check attachments
        for attachment in message.attachments:
            if self._is_image(attachment.filename):
                try:
                    image_data = await attachment.read()
                    images.append((image_data, attachment.filename))
                    logger.info(f"Downloaded attachment: {attachment.filename}")
                except Exception as e:
                    logger.error(f"Failed to download attachment {attachment.filename}: {e}")
        
        # Check embeds for images
        for embed in message.embeds:
            if embed.type == 'image' and embed.url:
                try:
                    image_data, filename = await self._download_url(embed.url)
                    if image_data:
                        images.append((image_data, filename))
                        logger.info(f"Downloaded embed image: {filename}")
                except Exception as e:
                    logger.error(f"Failed to download embed image {embed.url}: {e}")
            
            # Check embed thumbnail
            if embed.thumbnail and embed.thumbnail.url:
                try:
                    image_data, filename = await self._download_url(embed.thumbnail.url)
                    if image_data:
                        images.append((image_data, filename))
                        logger.info(f"Downloaded embed thumbnail: {filename}")
                except Exception as e:
                    logger.error(f"Failed to download embed thumbnail: {e}")
            
            # Check embed image
            if embed.image and embed.image.url:
                try:
                    image_data, filename = await self._download_url(embed.image.url)
                    if image_data:
                        images.append((image_data, filename))
                        logger.info(f"Downloaded embed image: {filename}")
                except Exception as e:
                    logger.error(f"Failed to download embed image: {e}")
        
        return images
    
    def _is_image(self, filename: str) -> bool:
        """Check if a filename is an image"""
        image_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp'}
        return Path(filename).suffix.lower() in image_extensions
    
    async def _download_url(self, url: str) -> Optional[tuple[bytes, str]]:
        """Download an image from a URL"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        data = await response.read()
                        # Extract filename from URL
                        filename = url.split('/')[-1].split('?')[0]
                        if not self._is_image(filename):
                            filename = 'image.jpg'
                        return data, filename
        except Exception as e:
            logger.error(f"Failed to download URL {url}: {e}")
        
        return None


def main():
    """Main entry point"""
    logger.info("Starting Nixplay Discord Bridge Bot...")
    
    # Load configuration
    config = Config.from_file()
    
    # Create and run bot
    bot = NixplayBot(config)
    
    try:
        bot.run(config.discord_token)
    except discord.LoginFailure:
        logger.error("Failed to login. Please check your Discord token.")
        sys.exit(1)
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()

