import json
import os
import logging
from typing import Dict, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

DATA_DIR = "data"
DRAFTS_FILE = os.path.join(DATA_DIR, "reaction_roles.json")
CONFIG_FILE = os.path.join(DATA_DIR, "config.json")

if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

class DataManager:
    """Handles loading and saving of reaction role drafts and config"""

    def __init__(self):
        self.reaction_roles: Dict[str, Dict[str, dict]] = {}
        self.config = self.load_config()
        self.load_reaction_roles()

    def get_draft(self, guild_id: str, draft_name: str) -> Optional[dict]:
        """Get a specific draft by name"""
        guild_drafts = self.get_guild_drafts(guild_id)
        return guild_drafts.get(draft_name)

    def delete_draft(self, guild_id: str, draft_name: str) -> bool:
        """Delete a specific draft"""
        if guild_id in self.reaction_roles and draft_name in self.reaction_roles[guild_id]:
            del self.reaction_roles[guild_id][draft_name]
            self.save_reaction_roles()
            return True
        return False

    def save_draft(self, guild_id: str, draft_name: str, data: dict):
        """Save a draft embed under the given guild"""
        if guild_id not in self.reaction_roles:
            self.reaction_roles[guild_id] = {}
        self.reaction_roles[guild_id][draft_name] = data
        self.save_reaction_roles()

    def load_config(self) -> dict:
        """Load config from file"""
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                logger.info("✅ Config loaded")
                return data
            except Exception as e:
                logger.error(f"❌ Failed to load config: {e}")
                return {}
        else:
            logger.warning("⚠️ Config file not found, returning empty config")
            return {}

    def load_reaction_roles(self):
        """Load reaction role drafts from file"""
        if os.path.exists(DRAFTS_FILE):
            try:
                with open(DRAFTS_FILE, "r", encoding="utf-8") as f:
                    self.reaction_roles = json.load(f)
                logger.info("✅ Reaction role drafts loaded")
            except Exception as e:
                logger.error(f"❌ Failed to load drafts: {e}")
                self.reaction_roles = {}
        else:
            logger.warning("⚠️ Drafts file not found, starting fresh")
            self.reaction_roles = {}

    def save_reaction_roles(self):
        """Save reaction role drafts to file"""
        try:
            with open(DRAFTS_FILE, "w", encoding="utf-8") as f:
                json.dump(self.reaction_roles, f, indent=4, ensure_ascii=False)
            logger.info("💾 Reaction role drafts saved")
        except Exception as e:
            logger.error(f"❌ Failed to save drafts: {e}")

    def get_guild_drafts(self, guild_id: str) -> Dict[str, dict]:
        """Get all drafts for a guild"""
        return self.reaction_roles.get(guild_id, {})

    def get_embed_data(self, guild_id: str, message_id: str) -> Optional[dict]:
        """Get embed data by message ID"""
        return self.reaction_roles.get(guild_id, {}).get(message_id)

    def save_embed_data(self, guild_id: str, message_id: str, embed_data: Dict):
        """Save embed data for reaction roles"""
        if guild_id not in self.reaction_roles:
            self.reaction_roles[guild_id] = {}

        if "buttons" not in embed_data:
            embed_data["buttons"] = []

        if "created_at" not in embed_data:
            embed_data["created_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        self.reaction_roles[guild_id][message_id] = embed_data
        self.save_reaction_roles()
        logger.info(f"📌 Embed data saved: {message_id} for guild {guild_id}")

    def delete_embed_data(self, guild_id: str, message_id: str):
        """Delete a specific embed"""
        if guild_id in self.reaction_roles and message_id in self.reaction_roles[guild_id]:
            del self.reaction_roles[guild_id][message_id]
            self.save_reaction_roles()
            logger.info(f"🗑️ Embed data deleted: {message_id} from guild {guild_id}")

    def load_reaction_role_data(self):
        """Load all reaction role data for persistent views"""
        return self.reaction_roles

    def cleanup_old_embeds(self, max_age_days: int = 30):
        """Delete embed messages older than X days"""
        now = datetime.now()
        total_deleted = 0

        for guild_id, messages in self.reaction_roles.items():
            to_delete = []
            for message_id, data in messages.items():
                timestamp_str = data.get("created_at")
                if timestamp_str:
                    try:
                        timestamp = datetime.strptime(timestamp_str, "%Y-%m-%d %H:%M:%S")
                        age = (now - timestamp).days
                        if age > max_age_days:
                            to_delete.append(message_id)
                    except:
                        continue
            for msg_id in to_delete:
                del self.reaction_roles[guild_id][msg_id]
                total_deleted += 1
                logger.info(f"🧹 Old embed removed: {msg_id} from guild {guild_id}")

        if total_deleted > 0:
            self.save_reaction_roles()
            logger.info(f"🧼 Total old embeds cleaned: {total_deleted}")
