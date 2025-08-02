# Overview

Hoshi is an Enhanced Discord Reaction Role Bot designed to create and manage customizable reaction-role embeds with comprehensive draft management. The bot enables Discord server administrators to create interactive embedded messages with buttons that assign roles to users when clicked. It supports both single and double embed formats, automatic draft saving, and includes multi-language support (Arabic/English).

The bot focuses on providing an intuitive user experience through slash commands and modal interfaces, with robust permission management and data persistence capabilities.

## Recent Status (August 1, 2025)
- ✅ Bot successfully deployed and connected to Discord
- ✅ All existing data preserved (drafts, reaction roles, server whitelist)
- ✅ 10 slash commands synced across 6 authorized servers
- ✅ Comprehensive Arabic/English bilingual interface implemented
- ✅ Button color feedback system working (gray → green)
- ✅ Server restrictions active (6 whitelisted servers)
- ✅ Bot status updated to "Streaming gg./yozo"
- ✅ Updated button system: no default emojis unless user specifies
- ✅ Flexible button format: "Role Name | Text" or "Role Name | Text | Emoji"
- ✅ All input fields now optional in embed creation
- ✅ Embed list shows clickable channel links with direct message navigation

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Bot Framework
- **Discord.py Library**: Uses the modern discord.py async framework with slash commands and UI components
- **Command System**: Implements Discord application commands (slash commands) organized into separate cog modules
- **Event Handling**: Utilizes Discord intents for message content, guilds, and members

## Modular Command Structure
The bot follows a modular architecture with three main command categories:
- **Embed Commands**: Handle creation, editing, and management of reaction role embeds
- **Draft Commands**: Manage saved draft templates for reusability
- **Admin Commands**: Provide server owner controls for role permissions

## Data Persistence
- **JSON-based Storage**: Uses local JSON files for data persistence without external database dependencies
- **Three Data Domains**: 
  - Configuration settings (bot settings, permissions, server whitelist)
  - Draft templates (user-saved embed templates)
  - Active reaction roles (deployed embed data with role mappings)
- **Automatic Saving**: Implements auto-save functionality for drafts during embed creation

## Permission System
- **Multi-layer Authorization**: Server whitelist, role-based permissions, and Discord permission fallbacks
- **Flexible Role Management**: Configurable allowed roles with fallback to Discord's native manage_roles permission
- **Owner Privileges**: Special permissions for server owners to manage bot settings

## User Interface Components
- **Modal Forms**: Discord modals for complex embed creation with multiple input fields
- **Interactive Buttons**: Custom button views for role assignment functionality
- **Bilingual Support**: Arabic and English language support throughout the interface

## Validation and Error Handling
- **Input Validation**: Comprehensive validation for embed titles, descriptions, URLs, and color codes
- **Length Limits**: Enforces Discord's embed limitations and custom bot restrictions
- **Error Messaging**: Bilingual error messages with clear user guidance

# External Dependencies

## Discord API Integration
- **Discord.py**: Primary library for Discord bot functionality and API interactions
- **Discord Intents**: Requires message content, guild, and member intents for full functionality
- **Discord Permissions**: Bot requires manage_roles, send_messages, embed_links, use_slash_commands, and attach_files permissions

## Environment Configuration
- **Discord Bot Token**: Requires DISCORD_BOT_TOKEN environment variable for authentication
- **No External Databases**: Uses local JSON file storage, eliminating external database dependencies

## Third-party Services
- **Image Hosting**: Supports external image URLs for embed images (users provide their own image hosting)
- **Logging**: Built-in Python logging with file and console output

## Development Dependencies
- **Python 3.8+**: Requires modern Python version for async/await syntax and Discord.py compatibility
- **JSON Handling**: Built-in Python JSON library for data serialization
- **File System**: Local file system access for data persistence and logging