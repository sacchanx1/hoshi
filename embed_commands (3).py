"""
Embed creation and management commands
"""

import discord
from discord.ext import commands
from discord import app_commands
import json
from datetime import datetime
import logging

from views.embed_modal import EmbedModal
from views.role_buttons import RoleButtonView
from utils.validation import EmbedValidator

logger = logging.getLogger(__name__)

class EmbedCommands(commands.Cog):
    """Commands for creating and managing embeds"""
    
    def __init__(self, bot):
        self.bot = bot
        self.validator = EmbedValidator()
    
    @app_commands.command(name="embed-create-single", description="إنشاء ايمبد مفرد / Create a single embed")
    @app_commands.describe(draft_name="اسم المسودة / Draft name")
    async def embed_create_single(self, interaction: discord.Interaction, draft_name: str = ""):
        """Create a single embed with reaction roles"""
        if not interaction.guild:
            await interaction.response.send_message(
                "❌ هذا الأمر يعمل في السيرفرات فقط\n❌ This command only works in servers",
                ephemeral=True
            )
            return
            
        if not self.bot.permission_manager.check_user_permission(interaction.user, interaction.guild):
            await interaction.response.send_message(
                "❌ ليس لديك صلاحية لاستخدام هذا الأمر\n❌ You don't have permission to use this command",
                ephemeral=True
            )
            return
        
        # Generate draft name if not provided
        if not draft_name:
            draft_name = f"embed_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Create and show modal
        modal = EmbedModal(
            bot=self.bot,
            embed_type="single",
            draft_name=draft_name,
            title="إنشاء ايمبد مفرد / Create Single Embed"
        )
        await interaction.response.send_modal(modal)
    
    @app_commands.command(name="embed-create-double", description="إنشاء ايمبد مزدوج / Create a double embed")
    @app_commands.describe(draft_name="اسم المسودة / Draft name")
    async def embed_create_double(self, interaction: discord.Interaction, draft_name: str = ""):
        """Create a double embed (image + description with buttons)"""
        if not interaction.guild:
            await interaction.response.send_message(
                "❌ هذا الأمر يعمل في السيرفرات فقط\n❌ This command only works in servers",
                ephemeral=True
            )
            return
            
        if not self.bot.permission_manager.check_user_permission(interaction.user, interaction.guild):
            await interaction.response.send_message(
                "❌ ليس لديك صلاحية لاستخدام هذا الأمر\n❌ You don't have permission to use this command",
                ephemeral=True
            )
            return
        
        # Generate draft name if not provided
        if not draft_name:
            draft_name = f"embed_double_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Create and show modal
        modal = EmbedModal(
            bot=self.bot,
            embed_type="double",
            draft_name=draft_name,
            title="إنشاء ايمبد مزدوج / Create Double Embed"
        )
        await interaction.response.send_modal(modal)
    
    @app_commands.command(name="embed-message-edit", description="تعديل رسالة ايمبد موجودة / Edit existing embed message")
    @app_commands.describe(message_id="معرف الرسالة / Message ID")
    async def embed_message_edit(self, interaction: discord.Interaction, message_id: str):
        """Edit an existing embed message"""
        if not interaction.guild:
            await interaction.response.send_message(
                "❌ هذا الأمر يعمل في السيرفرات فقط\n❌ This command only works in servers",
                ephemeral=True
            )
            return
            
        if not self.bot.permission_manager.check_user_permission(interaction.user, interaction.guild):
            await interaction.response.send_message(
                "❌ ليس لديك صلاحية لاستخدام هذا الأمر\n❌ You don't have permission to use this command",
                ephemeral=True
            )
            return
        
        try:
            # Find the embed data
            guild_id = str(interaction.guild.id)
            embed_data = self.bot.data_manager.get_embed_data(guild_id, message_id)
            
            if not embed_data:
                await interaction.response.send_message(
                    "❌ لم يتم العثور على الايمبد\n❌ Embed not found",
                    ephemeral=True
                )
                return
            
            # Ensure roles (buttons) are loaded for modal and view
            roles = embed_data.get("roles", [])
            
            # Create modal with existing data
            modal = EmbedModal(
                bot=self.bot,
                embed_type="edit",
                title="تعديل الايمبد / Edit Embed",
                existing_data=embed_data,
                message_id=message_id
            )
            
            # Attach roles to modal so it can save them later if needed
            modal.roles = roles
            
            await interaction.response.send_modal(modal)
            
        except Exception as e:
            logger.error(f"Error in embed edit: {e}")
            await interaction.response.send_message(
                "❌ حدث خطأ في تحميل بيانات الايمبد\n❌ Error loading embed data",
                ephemeral=True
            )
    
    @app_commands.command(name="embed-message-list", description="قائمة رسائل الايمبد / List embed messages")
    async def embed_message_list(self, interaction: discord.Interaction):
        """List all embed messages created by the bot"""
        if not interaction.guild:
            await interaction.response.send_message(
                "❌ هذا الأمر يعمل في السيرفرات فقط\n❌ This command only works in servers",
                ephemeral=True
            )
            return
            
        if not self.bot.permission_manager.check_user_permission(interaction.user, interaction.guild):
            await interaction.response.send_message(
                "❌ ليس لديك صلاحية لاستخدام هذا الأمر\n❌ You don't have permission to use this command",
                ephemeral=True
            )
            return
        
        guild_id = str(interaction.guild.id)
        embeds = self.bot.data_manager.get_guild_embeds(guild_id)
        
        if not embeds:
            await interaction.response.send_message(
                "📭 لا توجد رسائل ايمبد في هذا السيرفر\n📭 No embed messages found in this server",
                ephemeral=True
            )
            return
        
        # Create embed list
        embed = discord.Embed(
            title="🌟 قائمة رسائل الايمبد / Embed Messages List",
            color=0x7135ED,
            timestamp=datetime.now()
        )
        
        for message_id, data in embeds.items():
            channel = self.bot.get_channel(data.get('channel_id'))
            if channel:
                channel_link = f"<#{channel.id}>"
                try:
                    # Try to create a direct message link
                    message_link = f"https://discord.com/channels/{interaction.guild.id}/{channel.id}/{message_id}"
                    channel_display = f"[#{channel.name}]({message_link})"
                except:
                    channel_display = channel_link
            else:
                channel_display = "Unknown Channel"
            
            embed.add_field(
                name=f"📝 {data.get('embed_title', 'No Title')[:50]}",
                value=f"**ID:** {message_id}\n**القناة / Channel:** {channel_display}\n**الأزرار / Buttons:** {len(data.get('roles', []))}",
                inline=True
            )
        
        embed.set_footer(text="⭐ استخدم /embed-message-edit مع معرف الرسالة للتعديل")
        await interaction.response.send_message(embed=embed, ephemeral=True)
