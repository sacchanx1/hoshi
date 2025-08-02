"""
Validation utilities for embed and role data
"""

import re
import discord
import logging
from typing import Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

class EmbedValidator:
    """Validates embed data and user inputs"""
    
    def __init__(self):
        self.max_embed_title = 256
        self.max_embed_description = 4096
        self.max_button_text = 80
        self.max_roles_per_embed = 25
        self.max_image_url = 500
    
    def validate_embed_data(self, data: Dict) -> Tuple[bool, List[str]]:
        """Validate complete embed data"""
        errors = []
        
        # Validate title (optional)
        title = data.get('embed_title', '')
        if title and len(title) > self.max_embed_title:
            errors.append(f"❌ العنوان طويل جداً (الحد الأقصى {self.max_embed_title}) / Title too long (max {self.max_embed_title})")
        
        # Validate description
        description = data.get('embed_description', '')
        if len(description) > self.max_embed_description:
            errors.append(f"❌ الوصف طويل جداً (الحد الأقصى {self.max_embed_description}) / Description too long (max {self.max_embed_description})")
        
        # Validate image URL
        image_url = data.get('image_url', '')
        if image_url and not self.is_valid_url(image_url):
            errors.append("❌ رابط الصورة غير صحيح / Invalid image URL")
        elif image_url and len(image_url) > self.max_image_url:
            errors.append(f"❌ رابط الصورة طويل جداً (الحد الأقصى {self.max_image_url}) / Image URL too long (max {self.max_image_url})")
        
        # Validate color
        color = data.get('color')
        if color is not None and not self.is_valid_color(color):
            errors.append("❌ كود اللون غير صحيح / Invalid color code")
        
        # Validate roles (optional)
        roles = data.get('roles', [])
        if len(roles) > self.max_roles_per_embed:
            errors.append(f"❌ عدد الأزرار كثير جداً (الحد الأقصى {self.max_roles_per_embed}) / Too many buttons (max {self.max_roles_per_embed})")
        elif roles:  # Only validate if roles exist
            role_errors = self.validate_roles(roles)
            errors.extend(role_errors)
        
        return len(errors) == 0, errors
    
    def validate_roles(self, roles: List[Dict]) -> List[str]:
        """Validate role button data"""
        errors = []
        seen_roles = set()
        seen_texts = set()
        
        for i, role_data in enumerate(roles):
            role_name = role_data.get('role_name', '').strip()
            button_text = role_data.get('button_text', '').strip()
            
            # Check role name
            if not role_name:
                errors.append(f"❌ اسم الرول مطلوب للزر {i+1} / Role name required for button {i+1}")
            elif role_name in seen_roles:
                errors.append(f"❌ الرول مكرر: {role_name} / Duplicate role: {role_name}")
            else:
                seen_roles.add(role_name)
            
            # Check button text
            if not button_text:
                errors.append(f"❌ نص الزر مطلوب للزر {i+1} / Button text required for button {i+1}")
            elif len(button_text) > self.max_button_text:
                errors.append(f"❌ نص الزر طويل جداً للزر {i+1} (الحد الأقصى {self.max_button_text}) / Button text too long for button {i+1} (max {self.max_button_text})")
            elif button_text in seen_texts:
                errors.append(f"❌ نص الزر مكرر: {button_text} / Duplicate button text: {button_text}")
            else:
                seen_texts.add(button_text)
        
        return errors
    
    def is_valid_url(self, url: str) -> bool:
        """Check if URL is valid"""
        url_pattern = re.compile(
            r'^https?://'  # http:// or https://
            r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain...
            r'localhost|'  # localhost...
            r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
            r'(?::\d+)?'  # optional port
            r'(?:/?|[/?]\S+)$', re.IGNORECASE)
        return url_pattern.match(url) is not None
    
    def is_valid_color(self, color) -> bool:
        """Check if color is valid"""
        if isinstance(color, int):
            return 0 <= color <= 0xFFFFFF
        elif isinstance(color, str):
            # Check hex format
            if color.startswith('#'):
                color = color[1:]
            if re.match(r'^[0-9A-Fa-f]{6}$', color):
                return True
        return False
    
    def parse_color(self, color_input: str) -> Optional[int]:
        """Parse color input to integer"""
        if not color_input:
            return None
        
        color_input = color_input.strip()
        
        # Remove # if present
        if color_input.startswith('#'):
            color_input = color_input[1:]
        
        # Try to parse as hex
        try:
            color_int = int(color_input, 16)
            if 0 <= color_int <= 0xFFFFFF:
                return color_int
        except ValueError:
            pass
        
        return None
    
    def validate_draft_name(self, name: str) -> Tuple[bool, str]:
        """Validate draft name"""
        if not name or not name.strip():
            return False, "❌ اسم المسودة مطلوب / Draft name is required"
        
        name = name.strip()
        
        if len(name) > 50:
            return False, "❌ اسم المسودة طويل جداً (الحد الأقصى 50) / Draft name too long (max 50)"
        
        # Check for invalid characters
        if re.search(r'[<>:"/\\|?*]', name):
            return False, "❌ اسم المسودة يحتوي على أحرف غير مسموحة / Draft name contains invalid characters"
        
        return True, ""
    
    def validate_guild_roles(self, guild: discord.Guild, role_names: List[str]) -> Tuple[List[discord.Role], List[str]]:
        """Validate that role names exist in guild"""
        found_roles = []
        missing_roles = []
        
        guild_roles = {role.name: role for role in guild.roles}
        
        for role_name in role_names:
            if role_name in guild_roles:
                found_roles.append(guild_roles[role_name])
            else:
                missing_roles.append(role_name)
        
        return found_roles, missing_roles
