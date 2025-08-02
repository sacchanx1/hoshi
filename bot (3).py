"""
Main bot class for Hoshi - Enhanced Reaction Role Bot
"""

import discord
from discord.ext import commands
import logging
import json
from datetime import datetime
import os
from dotenv import load_dotenv

# تحميل متغيرات البيئة من ملف .env
load_dotenv()

# قراءة توكن البوت من متغير البيئة
token = os.getenv("DISCORD_BOT_TOKEN")
if not token:
    raise RuntimeError("DISCORD_BOT_TOKEN environment variable not found!")

from commands.embed_commands import EmbedCommands
from commands.draft_commands import DraftCommands
from commands.admin_commands import AdminCommands
from utils.data_manager import DataManager
from utils.permissions import PermissionManager

logger = logging.getLogger(__name__)

class HoshiBot(commands.Bot):
    """Main bot class with enhanced reaction role functionality"""

    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        intents.guilds = True
        intents.members = True

        super().__init__(
            command_prefix='!',
            intents=intents,
            help_command=None
        )

        # Initialize managers
        self.data_manager = DataManager()
        self.permission_manager = PermissionManager()

        # Connect permission manager to data manager
        self.permission_manager.set_data_manager(self.data_manager)

        # Load data on startup
        self.data_manager.load_reaction_roles()

    async def setup_hook(self):
        """Setup hook called when bot is ready"""
        # Add command cogs
        await self.add_cog(EmbedCommands(self))
        await self.add_cog(DraftCommands(self))
        await self.add_cog(AdminCommands(self))

        # Sync slash commands
        try:
            synced = await self.tree.sync()
            logger.info(f"Synced {len(synced)} command(s)")
        except Exception as e:
            logger.error(f"Failed to sync commands: {e}")

    async def on_ready(self):
        """Called when bot is ready"""
        logger.info(f"Bot logged in as {self.user} (ID: {self.user.id})")
        logger.info(f"Connected to {len(self.guilds)} guild(s)")

        for guild in self.guilds:
            logger.info(f"- {guild.name} (ID: {guild.id})")

    # Set bot status
        activity = discord.Streaming(
            name="gg./yozo",
            url="https://twitch.tv"
        )
        await self.change_presence(activity=activity)

    # ✅ Register persistent views
        from views.role_buttons import PersistentRoleButtonView

        try:
    # Load from reaction_roles.json instead of drafts
            for guild_id, messages in self.data_manager.reaction_roles.items():
                for message_id, embed_data in messages.items():
                    roles = embed_data.get("roles", [])
                    if roles:
                        role_mapping = {}
                        for role_data in roles:
                            role_id = role_data.get("role_id")
                            if role_id:
                                role_mapping[role_id] = {
                                    "text": role_data.get("button_text", ""),
                                    "emoji": role_data.get("emoji")
                                }
                
                        if role_mapping:
                            view = PersistentRoleButtonView(role_mapping)
                            self.add_view(view)
            logger.info("✅ Persistent role button views registered.")
        except Exception as e:
            logger.error(f"❌ Failed to register persistent views: {e}")
    
    async def on_guild_join(self, guild):
        """Handle bot joining a new guild"""
        # Check if guild is whitelisted
        if not self.permission_manager.is_server_allowed(guild.id):
            logger.warning(f"Unauthorized guild join attempt: {guild.name} (ID: {guild.id})")
            await guild.leave()
            return
        
        logger.info(f"Joined authorized guild: {guild.name} (ID: {guild.id})")
        
        # Send welcome message
        await self.send_welcome_message(guild)
    
    async def send_welcome_message(self, guild):
        """Send welcome message to guild"""
        # Find the first text channel the bot can send messages to
        for channel in guild.text_channels:
            if channel.permissions_for(guild.me).send_messages:
                try:
                    embed = discord.Embed(
                        title="🌟 مرحباً! أنا هوشي",
                        description="بوت مصمم لأزرار رولات ذكية\nلتفاصيل أكثر، `/help`",
                        color=0x7135ED
                    )
                    embed.add_field(
                        name="✨ Welcome! I'm Hoshi",
                        value="A bot designed for smart role buttons\nFor more details, `/help`",
                        inline=False
                    )
                    embed.set_footer(text="⭐ Powered by Stardust Technology")
                    
                    await channel.send(embed=embed)
                    break
                except Exception as e:
                    logger.error(f"Failed to send welcome message: {e}")
                    continue
    
    async def on_interaction(self, interaction):
        """Handle all interactions"""
        # Check if server is allowed
        if interaction.guild and not self.permission_manager.is_server_allowed(interaction.guild.id):
            await interaction.response.send_message(
                "❌ هذا البوت غير مسموح في هذا السيرفر\n❌ This bot is not authorized for this server",
                ephemeral=True
            )
            return
       
    
    async def close(self):
        """Clean shutdown"""
        logger.info("Shutting down bot...")
        await super().close()
