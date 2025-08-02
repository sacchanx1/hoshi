import discord
import logging
from typing import List

logger = logging.getLogger(__name__)

class PermissionManager:
    """Manages bot permissions and access control"""
    
    def __init__(self):
        self.data_manager = None  # Will be set by bot
    
    def set_data_manager(self, data_manager):
        """Set the data manager reference"""
        self.data_manager = data_manager
    
    def is_server_allowed(self, guild_id: int) -> bool:
        """Check if a server is in the whitelist"""
        if not self.data_manager:
            return True  # Fallback if data manager not set
        
        config = self.data_manager.config
        whitelist = config.get('server_whitelist', {})
        
        if not whitelist.get('enabled', False):
            return True
        
        allowed_ids = whitelist.get('allowed_server_ids', [])
        return str(guild_id) in allowed_ids
    
    def check_user_permission(self, user: discord.Member, guild: discord.Guild) -> bool:
        """Check if user has permission to use bot commands"""
        if not self.data_manager:
            return True  # Fallback if data manager not set
        
        # Server owner always has permission
        if user.id == guild.owner_id:
            return True
        
        config = self.data_manager.config
        permissions = config.get('permissions', {})
        allowed_roles_config = permissions.get('allowed_roles', {})
        
        # If allowed roles system is disabled, check for manage_roles permission
        if not allowed_roles_config.get('enabled', True):
            return user.guild_permissions.manage_roles
        
        # Check if user has any allowed role
        allowed_role_names = allowed_roles_config.get('role_names', [])
        user_role_names = [role.name for role in user.roles]
        
        for role_name in allowed_role_names:
            if role_name in user_role_names:
                return True
        
        # Fallback to permissions if enabled
        if allowed_roles_config.get('fallback_to_permissions', True):
            return user.guild_permissions.manage_roles
        
        return False
    
    def get_required_permissions(self) -> List[str]:
        """Get list of required bot permissions"""
        if not self.data_manager:
            return []
        
        config = self.data_manager.config
        return config.get('permissions', {}).get('required_bot_permissions', [])
    
    def check_bot_permissions(self, guild: discord.Guild, bot_member: discord.Member) -> tuple:
        """Check if bot has all required permissions"""
        required_perms = self.get_required_permissions()
        missing_perms = []
        
        for perm_name in required_perms:
            if hasattr(bot_member.guild_permissions, perm_name):
                if not getattr(bot_member.guild_permissions, perm_name):
                    missing_perms.append(perm_name)
        
        return len(missing_perms) == 0, missing_perms
    
    def can_manage_role(self, guild: discord.Guild, bot_member: discord.Member, target_role: discord.Role) -> bool:
        """Check if bot can manage a specific role"""
        if not bot_member.guild_permissions.manage_roles:
            return False
        
        if bot_member.top_role <= target_role:
            return False
        
        if target_role.managed:
            return False
        
        return True
