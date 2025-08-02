"""
Role button views for reaction roles
"""

import discord
from discord import ui
import logging
from typing import Dict

logger = logging.getLogger(__name__)

class RoleButtonView(ui.View):
    """View containing role buttons for reaction roles"""
    
    def __init__(self, role_mapping: Dict[int, dict], timeout=None):
        super().__init__(timeout=timeout)
        self.role_mapping = role_mapping  # {role_id: {'text': str, 'emoji': str or None}}
        
        # Create buttons for each role
        self.create_role_buttons()
    
    def create_role_buttons(self):
        """Create buttons for all roles"""
        for role_id, button_data in self.role_mapping.items():
            button = RoleButton(role_id, button_data['text'], button_data.get('emoji'))
            self.add_item(button)

class RoleButton(ui.Button):
    """Individual role button"""
    
    def __init__(self, role_id: int, button_text: str, emoji: str = None):
        self.role_id = role_id
        self.custom_emoji = emoji
        
        # مهم جدًا: تعيين custom_id فريد لكل زر بناءً على role_id
        custom_id = f"role_button_{role_id}"
        
        super().__init__(
            style=discord.ButtonStyle.gray,
            label=button_text,
            emoji=emoji,
            custom_id=custom_id  # << بدون هذا لن تكون الأزرار Persistent
        )
    
    async def callback(self, interaction: discord.Interaction):
        """Handle button click"""
        try:
            # Get the role
            role = interaction.guild.get_role(self.role_id)
            if not role:
                await interaction.response.send_message(
                    "❌ الرول غير موجود\n❌ Role not found",
                    ephemeral=True
                )
                return
            
            # Check if bot can manage this role
            bot_member = interaction.guild.me
            if not bot_member.guild_permissions.manage_roles:
                await interaction.response.send_message(
                    "❌ ليس لدي صلاحية إدارة الأدوار\n❌ I don't have permission to manage roles",
                    ephemeral=True
                )
                return
            
            if bot_member.top_role <= role:
                await interaction.response.send_message(
                    "❌ لا يمكنني إدارة هذا الرول (الرول أعلى مني)\n❌ I cannot manage this role (role is higher than mine)",
                    ephemeral=True
                )
                return
            
            # Check if user has the role
            user = interaction.user
            if role in user.roles:
                # Remove role
                await user.remove_roles(role, reason="Reaction role removal")
                
                # Update button to gray
                self.style = discord.ButtonStyle.gray
                self.emoji = self.custom_emoji
                
                await interaction.response.edit_message(view=self.view)
                await interaction.followup.send(
                    f"➖ تم إزالة الرول: {role.mention}\n➖ Role removed: {role.mention}",
                    ephemeral=True
                )
            else:
                # Add role
                await user.add_roles(role, reason="Reaction role assignment")
                
                # Update button to green  
                self.style = discord.ButtonStyle.green
                self.emoji = "✅" if not self.custom_emoji else self.custom_emoji
                
                await interaction.response.edit_message(view=self.view)
                await interaction.followup.send(
                    f"➕ تم إضافة الرول: {role.mention}\n➕ Role added: {role.mention}",
                    ephemeral=True
                )
                
        except discord.Forbidden:
            await interaction.response.send_message(
                "❌ ليس لدي صلاحية لإدارة أدوارك\n❌ I don't have permission to manage your roles",
                ephemeral=True
            )
        except discord.HTTPException as e:
            logger.error(f"HTTP error in role button: {e}")
            await interaction.response.send_message(
                "❌ حدث خطأ في تحديث الرول\n❌ Error updating role",
                ephemeral=True
            )
        except Exception as e:
            logger.error(f"Unexpected error in role button: {e}")
            await interaction.response.send_message(
                "❌ حدث خطأ غير متوقع\n❌ An unexpected error occurred",
                ephemeral=True
            )
    
    async def update_button_state(self, user: discord.Member, role: discord.Role):
        """Update button visual state based on user's roles"""
        if role in user.roles:
            self.style = discord.ButtonStyle.green
            self.emoji = "✅" if not self.custom_emoji else self.custom_emoji
        else:
            self.style = discord.ButtonStyle.gray
            self.emoji = self.custom_emoji

class PersistentRoleButtonView(RoleButtonView):
    """Persistent view for role buttons that survives bot restarts"""
    
    def __init__(self, role_mapping: Dict[int, dict]):
        super().__init__(role_mapping, timeout=None)
    
    async def on_timeout(self):
        """This view should never timeout"""
        pass
