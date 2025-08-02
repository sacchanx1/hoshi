import discord
from discord import ui
import logging
from typing import Dict
from datetime import datetime

from utils.validation import EmbedValidator
from views.role_buttons import RoleButtonView

logger = logging.getLogger(__name__)

class EmbedModal(ui.Modal):
    """Modal for creating and editing embeds with role IDs"""

    def __init__(self, bot, embed_type: str, title: str, draft_name: str = None, existing_data: Dict = None, message_id: str = None):
        super().__init__(title=title, timeout=600)

        self.bot = bot
        self.embed_type = embed_type
        self.draft_name = draft_name
        self.existing_data = existing_data or {}
        self.message_id = message_id
        self.validator = EmbedValidator()

        self.roles = self.existing_data.get("roles", [])
        self.guild_id = existing_data.get("guild_id") if existing_data else None

        self.create_form_fields()

    def create_form_fields(self):
        self.embed_title = ui.TextInput(
            label="العنوان / Embed Title",
            placeholder="أدخل عنوان الايمبد / Enter embed title...",
            required=False,
            max_length=256,
            default=self.existing_data.get('embed_title', '')
        )
        self.add_item(self.embed_title)

        self.embed_description = ui.TextInput(
            label="الوصف / Description",
            placeholder="أدخل وصف الايمبد / Enter embed description...",
            style=discord.TextStyle.paragraph,
            required=False,
            max_length=4000,
            default=self.existing_data.get('embed_description', '')
        )
        self.add_item(self.embed_description)

        self.image_url = ui.TextInput(
            label="رابط الصورة / Image URL",
            placeholder="https://example.com/image.png",
            required=False,
            max_length=500,
            default=self.existing_data.get('image_url', '')
        )
        self.add_item(self.image_url)

        roles_text = self.format_roles_for_input(self.roles)
        self.roles_input = ui.TextInput(
            label="الأزرار / Buttons",
            placeholder="Role Name|Button Text\nRole Name|Button Text|Emoji",
            style=discord.TextStyle.paragraph,
            required=False,
            max_length=2000,
            default=roles_text
        )
        self.add_item(self.roles_input)

        color_hex = ''
        if 'color' in self.existing_data and self.existing_data['color']:
            color_hex = f"#{self.existing_data['color']:06x}"

        self.color_input = ui.TextInput(
            label="لون الايمبد / Embed Color (Hex)",
            placeholder="#7135ED أو 7135ED",
            required=False,
            max_length=7,
            default=color_hex
        )
        self.add_item(self.color_input)

    def format_roles_for_input(self, roles: list) -> str:
        lines = []
        guild = self.bot.get_guild(int(self.guild_id)) if self.guild_id else None

        for role_data in roles:
            role_id = role_data.get('role_id')
            if guild and role_id:
                role = guild.get_role(role_id)
                if role:
                    button_text = role_data.get('button_text', '')
                    emoji = role_data.get('emoji', '')
                    if emoji:
                        lines.append(f"{role.name}|{button_text}|{emoji}")
                    else:
                        lines.append(f"{role.name}|{button_text}")
        return '\n'.join(lines)

    def parse_roles_input(self, roles_text: str) -> list:
        roles = []
        lines = roles_text.strip().split('\n')

        for i, line in enumerate(lines, start=1):
            line = line.strip()
            if not line:
                continue

            parts = [part.strip() for part in line.split('|')]

            if len(parts) < 2:
                raise ValueError(f"❌ خطأ في صيغة السطر {i}: يجب أن يحتوي على 'Role Name | Button Text'")

            role_name, button_text = parts[0], parts[1]
            emoji = parts[2] if len(parts) == 3 else None

            if not role_name:
                raise ValueError(f"❌ اسم الرول مطلوب في السطر {i}")

            if not button_text:
                raise ValueError(f"❌ نص الزر مطلوب في السطر {i}")

            roles.append({
                'role_name': role_name,
                'button_text': button_text,
                'emoji': emoji
            })

        return roles

    async def on_submit(self, interaction: discord.Interaction):
        try:
            input_roles = self.parse_roles_input(self.roles_input.value)

            roles_data = []
            guild = interaction.guild

            for role_entry in input_roles:
                role_name = role_entry['role_name']
                role = discord.utils.get(guild.roles, name=role_name)

                if not role:
                    await interaction.followup.send(
                        f"❌ الرول غير موجود: {role_name}\n❌ Role not found: {role_name}", ephemeral=True
                    )
                    return

                if role.position >= guild.me.top_role.position:
                    await interaction.response.send_message(
                        f"❌ لا يمكنني تعيين الرول `{role_name}` لأن موقعه أعلى من أعلى رول لي!",
                        ephemeral=True
                    )
                    return

                roles_data.append({
                    'role_id': role.id,
                    'role_name': role_name,
                    'button_text': role_entry['button_text'],
                    'emoji': role_entry.get('emoji')
                })

            if len(roles_data) > 25:
                await interaction.response.send_message(
                    "❌ لا يمكن إضافة أكثر من 25 زر (Discord محدود بهذا العدد).",
                    ephemeral=True
                )
                return

            color_input = self.color_input.value.strip().lstrip("#")
            color_int = int(color_input, 16) if color_input else 0x7135ED

            embed_data = {
                'embed_title': self.embed_title.value.strip(),
                'embed_description': self.embed_description.value.strip(),
                'image_url': self.image_url.value.strip(),
                'color': color_int,
                'roles': roles_data,
                'guild_id': str(guild.id),
                'created_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }

            is_valid, errors = self.validator.validate_embed_data(embed_data)
            if not is_valid:
                error_message = '\n'.join(errors)
                await interaction.response.send_message(
                    f"❌ **أخطاء في البيانات:**\n```\n{error_message}\n```",
                    ephemeral=True
                )
                return

            if self.embed_type != 'edit' and self.draft_name:
                self.bot.data_manager.save_draft(
                    str(guild.id),
                    self.draft_name,
                    embed_data
                )

            await self.show_channel_selection(interaction, embed_data)

        except Exception as e:
            logger.error(f"Error in modal submission: {e}")
            await interaction.response.send_message(
                "❌ حدث خطأ في معالجة البيانات. حاول مرة أخرى.", ephemeral=True
            )

    async def show_channel_selection(self, interaction: discord.Interaction, embed_data: Dict):
        from views.channel_selection import ChannelSelectionView

        channels = [ch for ch in interaction.guild.text_channels if ch.permissions_for(interaction.guild.me).send_messages]

        if not channels:
            await interaction.response.send_message("❌ لا توجد قنوات متاحة للإرسال.", ephemeral=True)
            return

        options = [
            discord.SelectOption(
                label=f"#{channel.name}",
                value=str(channel.id),
                description=f"الإرسال في {channel.name}"
            ) for channel in channels[:25]
        ]

        view = ChannelSelectionView(self.bot, embed_data, self.embed_type, self.message_id)
        view.channel_select.options = options

        embed = discord.Embed(
            title="📍 اختيار القناة",
            description="اختر القناة التي تريد إرسال الايمبد إليها",
            color=0x7135ED
        )

        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)
