"""
Administrative commands for role and server management
"""

import discord
from discord.ext import commands
from discord import app_commands
import logging

logger = logging.getLogger(__name__)

class AdminCommands(commands.Cog):
    """Administrative commands"""
    
    def __init__(self, bot):
        self.bot = bot
    
    @app_commands.command(name="allowed-role-add", description="إضافة رول مسموح / Add allowed role (Owner only)")
    @app_commands.describe(role="الرول المراد إضافته / Role to add")
    async def allowed_role_add(self, interaction: discord.Interaction, role: discord.Role):
        """Add a role to the allowed roles list (Owner only)"""
        # Check if user is server owner
        if interaction.user.id != interaction.guild.owner_id:
            await interaction.response.send_message(
                "❌ هذا الأمر متاح لمالك السيرفر فقط\n❌ This command is only available to the server owner",
                ephemeral=True
            )
            return
        
        guild_id = str(interaction.guild.id)
        
        if self.bot.data_manager.add_allowed_role(guild_id, role.name):
            await interaction.response.send_message(
                f"✅ تم إضافة الرول: {role.mention}\n✅ Role added: {role.mention}",
                ephemeral=True
            )
        else:
            await interaction.response.send_message(
                f"⚠️ الرول موجود مسبقاً: {role.mention}\n⚠️ Role already exists: {role.mention}",
                ephemeral=True
            )
    
    @app_commands.command(name="allowed-role-delete", description="حذف رول مسموح / Delete allowed role (Owner only)")
    async def allowed_role_delete(self, interaction: discord.Interaction):
        """Delete a role from the allowed roles list (Owner only)"""
        # Check if user is server owner
        if interaction.user.id != interaction.guild.owner_id:
            await interaction.response.send_message(
                "❌ هذا الأمر متاح لمالك السيرفر فقط\n❌ This command is only available to the server owner",
                ephemeral=True
            )
            return
        
        guild_id = str(interaction.guild.id)
        allowed_roles = self.bot.data_manager.get_allowed_roles(guild_id)
        
        if not allowed_roles:
            await interaction.response.send_message(
                "📭 لا توجد أدوار مسموحة مخصصة\n📭 No custom allowed roles found",
                ephemeral=True
            )
            return
        
        # Create dropdown for role selection
        options = []
        for role_name in allowed_roles:
            options.append(discord.SelectOption(
                label=role_name,
                value=role_name,
                description=f"حذف رول / Delete role: {role_name}"
            ))
        
        if not options:
            await interaction.response.send_message(
                "📭 لا توجد أدوار مسموحة للحذف\n📭 No allowed roles to delete",
                ephemeral=True
            )
            return
        
        # Create view with dropdown
        view = RoleDeleteView(self.bot, guild_id, options)
        
        embed = discord.Embed(
            title="🗑️ حذف رول مسموح / Delete Allowed Role",
            description="اختر الرول المراد حذفه من القائمة\nSelect the role to delete from the list",
            color=0xFF6B6B
        )
        
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)

class RoleDeleteView(discord.ui.View):
    """View for role deletion dropdown"""
    
    def __init__(self, bot, guild_id, options):
        super().__init__(timeout=300)
        self.bot = bot
        self.guild_id = guild_id
        
        # Add dropdown
        self.role_select = RoleDeleteDropdown(bot, guild_id, options)
        self.add_item(self.role_select)

class RoleDeleteDropdown(discord.ui.Select):
    """Dropdown for selecting role to delete"""
    
    def __init__(self, bot, guild_id, options):
        self.bot = bot
        self.guild_id = guild_id
        
        super().__init__(
            placeholder="اختر رول للحذف / Select role to delete...",
            options=options,
            min_values=1,
            max_values=1
        )
    
    async def callback(self, interaction: discord.Interaction):
        """Handle role deletion"""
        role_name = self.values[0]
        
        if self.bot.data_manager.remove_allowed_role(self.guild_id, role_name):
            await interaction.response.send_message(
                f"✅ تم حذف الرول: {role_name}\n✅ Role deleted: {role_name}",
                ephemeral=True
            )
        else:
            await interaction.response.send_message(
                f"❌ فشل في حذف الرول: {role_name}\n❌ Failed to delete role: {role_name}",
                ephemeral=True
            )
