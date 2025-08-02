"""
Draft management commands
"""

import discord
from discord.ext import commands
from discord import app_commands
from datetime import datetime
import logging

from views.embed_modal import EmbedModal

logger = logging.getLogger(__name__)

class DraftCommands(commands.Cog):
    """Commands for managing drafts"""
    
    def __init__(self, bot):
        self.bot = bot
    
    @app_commands.command(name="draft-list", description="قائمة المسودات / List drafts")
    async def draft_list(self, interaction: discord.Interaction):
        """List all saved drafts"""
        if not self.bot.permission_manager.check_user_permission(interaction.user, interaction.guild):
            await interaction.response.send_message(
                "❌ ليس لديك صلاحية لاستخدام هذا الأمر\n❌ You don't have permission to use this command",
                ephemeral=True
            )
            return
        
        guild_id = str(interaction.guild.id)
        drafts = self.bot.data_manager.get_guild_drafts(guild_id)
        
        if not drafts:
            await interaction.response.send_message(
                "📭 لا توجد مسودات محفوظة\n📭 No saved drafts found",
                ephemeral=True
            )
            return
        
        # Create drafts list embed
        embed = discord.Embed(
            title="🌟 قائمة المسودات / Drafts List",
            color=0x7135ED,
            timestamp=datetime.now()
        )
        
        for draft_name, data in drafts.items():
            created_at = data.get('created_at', 'Unknown')
            roles_count = len(data.get('roles', []))
            
            embed.add_field(
                name=f"📝 {draft_name}",
                value=f"**العنوان / Title:** {data.get('embed_title', 'No Title')[:50]}\n**الأزرار / Buttons:** {roles_count}\n**تاريخ الإنشاء / Created:** {created_at}",
                inline=True
            )
        
        embed.set_footer(text="⭐ استخدم /draft-load لتحميل مسودة")
        await interaction.response.send_message(embed=embed, ephemeral=True)
    
    @app_commands.command(name="draft-load", description="تحميل مسودة / Load draft")
    @app_commands.describe(draft_name="اسم المسودة / Draft name")
    async def draft_load(self, interaction: discord.Interaction, draft_name: str):
        """Load a saved draft"""
        if not self.bot.permission_manager.check_user_permission(interaction.user, interaction.guild):
            await interaction.response.send_message(
                "❌ ليس لديك صلاحية لاستخدام هذا الأمر\n❌ You don't have permission to use this command",
                ephemeral=True
            )
            return
        
        guild_id = str(interaction.guild.id)
        draft_data = self.bot.data_manager.get_draft(guild_id, draft_name)
        
        if not draft_data:
            await interaction.response.send_message(
                f"❌ لم يتم العثور على المسودة: {draft_name}\n❌ Draft not found: {draft_name}",
                ephemeral=True
            )
            return
        
        # Create modal with draft data
        modal = EmbedModal(
            bot=self.bot,
            embed_type="single",
            draft_name=draft_name,
            title=f"تحميل المسودة / Load Draft: {draft_name}",
            existing_data=draft_data
        )
        await interaction.response.send_modal(modal)
    
    @app_commands.command(name="delete-draft", description="حذف مسودة / Delete draft")
    @app_commands.describe(draft_name="اسم المسودة / Draft name")
    async def delete_draft(self, interaction: discord.Interaction, draft_name: str):
        """Delete a saved draft"""
        if not self.bot.permission_manager.check_user_permission(interaction.user, interaction.guild):
            await interaction.response.send_message(
                "❌ ليس لديك صلاحية لاستخدام هذا الأمر\n❌ You don't have permission to use this command",
                ephemeral=True
            )
            return
        
        guild_id = str(interaction.guild.id)
        
        if self.bot.data_manager.delete_draft(guild_id, draft_name):
            await interaction.response.send_message(
                f"✅ تم حذف المسودة: {draft_name}\n✅ Draft deleted: {draft_name}",
                ephemeral=True
            )
        else:
            await interaction.response.send_message(
                f"❌ لم يتم العثور على المسودة: {draft_name}\n❌ Draft not found: {draft_name}",
                ephemeral=True
            )
    
    @app_commands.command(name="help", description="رسالة المساعدة / Help message")
    async def help_command(self, interaction: discord.Interaction):
        """Display help message with space theme"""
        embed = discord.Embed(
            title="🌌 مركز التحكم في هوشي / Hoshi Command Center",
            description="✨ بوت مصمم لأزرار رولات ذكية\n🌟 A bot designed for smart role buttons",
            color=0x7135ED,
            timestamp=datetime.now()
        )
        
        # Embed creation commands
        embed.add_field(
            name="🌟 إنشاء الايمبدز / Embed Creation",
            value="""
            🪐 `/embed-create-single` - إنشاء ايمبد مفرد / Create single embed
            🌙 `/embed-create-double` - إنشاء ايمبد مزدوج / Create double embed
            ⭐ `/embed-message-edit` - تعديل ايمبد موجود / Edit existing embed
            🌌 `/embed-message-list` - قائمة الايمبدز / List embeds
            """,
            inline=False
        )
        
        # Draft management
        embed.add_field(
            name="📝 إدارة المسودات / Draft Management",
            value="""
            🌠 `/draft-list` - قائمة المسودات / List drafts
            ✨ `/draft-load` - تحميل مسودة / Load draft
            🌟 `/delete-draft` - حذف مسودة / Delete draft
            """,
            inline=False
        )
        
        # Admin commands
        embed.add_field(
            name="👑 أوامر الإدارة / Admin Commands",
            value="""
            🚀 `/allowed-role-add` - إضافة رول مسموح / Add allowed role
            🛸 `/allowed-role-delete` - حذف رول مسموح / Delete allowed role
            """,
            inline=False
        )
        
        # Features
        embed.add_field(
            name="⚡ المميزات / Features",
            value="""
            🌟 حفظ تلقائي للمسودات / Auto-save drafts
            🎨 تخصيص الألوان والصور / Color & image customization
            🔄 تعديل مباشر بدون إعادة إرسال / Direct editing
            🛡️ تقييد السيرفرات / Server restrictions
            🌈 تغيير لون الأزرار عند الضغط / Button color feedback
            """,
            inline=False
        )
        
        embed.set_footer(
            text="هل تحتاج لمساعدة أكثر؟ تواصل مع sacchanx1 في الديسكورد\nNeed more help? Contact sacchanx1 on Discord",
            icon_url="https://cdn.discordapp.com/emojis/⭐.png"
        )
        
        await interaction.response.send_message(embed=embed, ephemeral=True)
