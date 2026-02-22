import asyncio
import random
from telethon import TelegramClient, events
from telethon.tl.functions.messages import SendReactionRequest
from telethon.tl.types import ReactionEmoji, Message
import logging
import sys
import os
from datetime import datetime

# Logging setup
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Bot configuration - YAHAN APNI VALUES DAALEIN
API_ID = 24436545  # Apna API ID yahan daalein (integer)
API_HASH = 'afa5558d3561cb2241ed836088b56098'  # Apna API Hash yahan daalein
BOT_TOKEN = '8564120171:AAFN-uwetm9IQ1LgfRlVVVvnT2hQRaem4Hg'  # Apna Bot Token yahan daalein

# Available reactions (updated for latest Telegram)
REACTIONS = [
    '👍', '👎', '❤', '🔥', '🥰', '👏', '😁', '🤔', '🤯', '😱', 
    '🤬', '😢', '🎉', '🤩', '🤮', '💩', '🙏', '👌', '🕊', '🤡',
    '🥱', '🥴', '😍', '🐳', '❤‍🔥', '🌚', '🌭', '💯', '🤣', '⚡',
    '🍌', '🏆', '💔', '🤨', '😐', '🍓', '🍾', '💋', '🖕', '😈',
    '😴', '😭', '🤓', '👻', '👨‍💻', '👀', '🎃', '🙈', '😇', '🤝',
    '🌚', '🌞', '💅', '👑', '🐒', '🦄', '🌈', '⭐', '🎯', '🎲'
]

# View intervals
VIEW_INTERVALS = [0.3, 0.5, 0.8, 1, 1.2, 1.5, 2]

class ReactionBot:
    def __init__(self):
        # Session file name with timestamp to avoid conflicts
        session_name = f'reaction_bot_{datetime.now().strftime("%Y%m%d")}'
        self.client = TelegramClient(session_name, API_ID, API_HASH)
        self.running = False
        self.stats = {
            'reactions_sent': 0,
            'views_generated': 0,
            'errors': 0,
            'start_time': datetime.now()
        }
        
    async def start(self):
        """Bot ko start karna"""
        try:
            await self.client.start(bot_token=BOT_TOKEN)
            print("\n" + "="*50)
            print("✅ BOT STARTED SUCCESSFULLY!")
            print("="*50)
            print("\n📝 Available Commands:")
            print("  /react [link] [count] - Reactions bhejein")
            print("  /views [link] [count] - Views generate karein")
            print("  /mix [link] [r_count] [v_count] - Mix effect")
            print("  /reactions - All reactions dikhayein")
            print("  /stats - Statistics dikhayein")
            print("  /stop - Process rokein")
            print("  /help - Detailed help")
            print("="*50 + "\n")
            
            # Register handlers
            self._register_handlers()
            
        except Exception as e:
            logger.error(f"Startup error: {e}")
            sys.exit(1)
    
    def _register_handlers(self):
        """Sab handlers register karna"""
        
        @self.client.on(events.NewMessage(pattern='/start'))
        async def start_handler(event):
            await event.reply(
                "🤖 **Welcome to Reaction/View Bot!**\n\n"
                "Main aapki madad kar sakta hoon reactions aur views badhane mein.\n"
                "**/help** use karein commands dekhne ke liye."
            )
            
        @self.client.on(events.NewMessage(pattern='/help'))
        async def help_handler(event):
            help_text = """
**📋 DETAILED COMMANDS:**

**1. Reactions Bhejna:**
   `/react [post_link] [count]`
   Example: `/react https://t.me/username/123 50`
   
**2. Views Generate Karna:**
   `/views [post_link] [count]`
   Example: `/views https://t.me/username/123 100`

**3. Mix Effect:**
   `/mix [post_link] [reaction_count] [view_count]`
   Example: `/mix https://t.me/username/123 30 50`

**4. Other Commands:**
   `/reactions` - Sab available reactions dekhein
   `/stats` - Bot statistics dekhein
   `/stop` - Current process rok dein

⚠️ **Important Notes:**
• Sirf public posts par kaam karega
• Rate limits ho sakte hain
• Educational purpose ke liye hai
• Telegram ToS violate kar sakta hai
            """
            await event.reply(help_text)
            
        @self.client.on(events.NewMessage(pattern='/reactions'))
        async def reactions_handler(event):
            reactions_list = []
            for i, reaction in enumerate(REACTIONS, 1):
                reactions_list.append(f"{i}. {reaction}")
            
            # Split into multiple messages if too long
            chunks = [reactions_list[i:i+20] for i in range(0, len(reactions_list), 20)]
            
            await event.reply("**Available Reactions:**\n\n" + "\n".join(chunks[0]))
            for chunk in chunks[1:]:
                await asyncio.sleep(0.5)
                await event.reply("\n".join(chunk))
            
        @self.client.on(events.NewMessage(pattern='/stats'))
        async def stats_handler(event):
            uptime = datetime.now() - self.stats['start_time']
            hours, remainder = divmod(uptime.seconds, 3600)
            minutes, seconds = divmod(remainder, 60)
            
            status = "🟢 Running" if self.running else "🔴 Idle"
            
            stats_text = f"""
**📊 BOT STATISTICS**

**Performance:**
📨 Reactions Sent: `{self.stats['reactions_sent']}`
👁 Views Generated: `{self.stats['views_generated']}`
❌ Errors: `{self.stats['errors']}`

**Status:**
⚡ Current Status: {status}
⏰ Uptime: `{hours}h {minutes}m {seconds}s`
🕒 Start Time: `{self.stats['start_time'].strftime('%Y-%m-%d %H:%M:%S')}`

**Success Rate:**
✅ Success: `{self._calculate_success_rate()}%`
            """
            await event.reply(stats_text)
            
        @self.client.on(events.NewMessage(pattern='/stop'))
        async def stop_handler(event):
            if self.running:
                self.running = False
                await event.reply("🛑 Process stopped successfully!")
            else:
                await event.reply("ℹ️ No active process running.")
            
        @self.client.on(events.NewMessage(pattern='/react'))
        async def react_handler(event):
            try:
                parts = event.message.text.split()
                if len(parts) < 3:
                    await event.reply("❌ **Usage:** `/react [post_link] [count]`\nExample: `/react https://t.me/username/123 50`")
                    return
                    
                if self.running:
                    await event.reply("⚠️ Another process is already running! Use /stop first or wait.")
                    return
                    
                link = parts[1]
                count = int(parts[2])
                
                if count > 1000:
                    await event.reply("⚠️ Maximum limit is 1000 reactions at a time.")
                    return
                
                # Send initial status
                status_msg = await event.reply(f"🔄 Processing...\nLink: `{link}`\nReactions: `{count}`")
                
                # Parse link
                message = await self._parse_link(link)
                if not message:
                    await status_msg.edit("❌ **Invalid link!**\nMake sure the post is public and link is correct.")
                    return
                    
                await status_msg.edit(f"✅ Starting {count} reactions...")
                await self.send_reactions(message, count, status_msg)
                
            except ValueError:
                await event.reply("❌ **Invalid count!** Please provide a valid number.")
            except Exception as e:
                await event.reply(f"❌ **Error:** `{str(e)}`")
                
        @self.client.on(events.NewMessage(pattern='/views'))
        async def views_handler(event):
            try:
                parts = event.message.text.split()
                if len(parts) < 3:
                    await event.reply("❌ **Usage:** `/views [post_link] [count]`\nExample: `/views https://t.me/username/123 100`")
                    return
                    
                if self.running:
                    await event.reply("⚠️ Another process is already running! Use /stop first or wait.")
                    return
                    
                link = parts[1]
                count = int(parts[2])
                
                if count > 2000:
                    await event.reply("⚠️ Maximum limit is 2000 views at a time.")
                    return
                
                status_msg = await event.reply(f"🔄 Processing...\nLink: `{link}`\nViews: `{count}`")
                
                message = await self._parse_link(link)
                if not message:
                    await status_msg.edit("❌ **Invalid link!**")
                    return
                    
                await status_msg.edit(f"✅ Starting {count} views...")
                await self.generate_views(message, count, status_msg)
                
            except ValueError:
                await event.reply("❌ **Invalid count!**")
            except Exception as e:
                await event.reply(f"❌ **Error:** `{str(e)}`")
                
        @self.client.on(events.NewMessage(pattern='/mix'))
        async def mix_handler(event):
            try:
                parts = event.message.text.split()
                if len(parts) < 4:
                    await event.reply("❌ **Usage:** `/mix [post_link] [reaction_count] [view_count]`\nExample: `/mix https://t.me/username/123 30 50`")
                    return
                    
                if self.running:
                    await event.reply("⚠️ Another process is already running! Use /stop first or wait.")
                    return
                    
                link = parts[1]
                reaction_count = int(parts[2])
                view_count = int(parts[3])
                
                if reaction_count > 500 or view_count > 1000:
                    await event.reply("⚠️ Maximum limits: 500 reactions and 1000 views at a time.")
                    return
                
                status_msg = await event.reply(f"🔄 Starting mix effect...\nReactions: {reaction_count}\nViews: {view_count}")
                
                message = await self._parse_link(link)
                if not message:
                    await status_msg.edit("❌ **Invalid link!**")
                    return
                
                # Run both tasks concurrently
                await asyncio.gather(
                    self.send_reactions(message, reaction_count, status_msg, is_mix=True),
                    self.generate_views(message, view_count, status_msg, is_mix=True)
                )
                
            except ValueError:
                await event.reply("❌ **Invalid counts!**")
            except Exception as e:
                await event.reply(f"❌ **Error:** `{str(e)}`")
    
    def _calculate_success_rate(self):
        """Success rate calculate karna"""
        total = self.stats['reactions_sent'] + self.stats['views_generated'] + self.stats['errors']
        if total == 0:
            return 100
        success = self.stats['reactions_sent'] + self.stats['views_generated']
        return round((success / total) * 100, 1)
    
    async def _parse_link(self, link):
        """Telegram link se message details nikalna (improved)"""
        try:
            # Remove trailing slash if present
            link = link.rstrip('/')
            
            if 't.me/' in link:
                # Handle different link formats
                if 't.me/c/' in link:  # Private channel link
                    parts = link.replace('https://t.me/c/', '').split('/')
                    if len(parts) >= 2:
                        channel_id = int(parts[0])
                        msg_id = int(parts[1])
                        # For private channels, we need to be a member
                        entity = await self.client.get_entity(int(f'-100{channel_id}'))
                else:  # Public channel/post
                    parts = link.replace('https://t.me/', '').split('/')
                    if len(parts) >= 2:
                        username = parts[0]
                        msg_id = int(parts[1])
                        entity = await self.client.get_entity(username)
                
                # Get the message
                message = await self.client.get_messages(entity, ids=msg_id)
                return message
            else:
                logger.error(f"Invalid link format: {link}")
                return None
                
        except ValueError as e:
            logger.error(f"Link parsing value error: {e}")
            return None
        except Exception as e:
            logger.error(f"Link parsing error: {e}")
            return None
    
    async def send_reactions(self, message, count, status_msg=None, is_mix=False):
        """Multiple reactions bhejna (improved)"""
        self.running = True
        successful = 0
        failed = 0
        
        try:
            for i in range(count):
                if not self.running:
                    break
                    
                try:
                    # Random reaction select
                    reaction = random.choice(REACTIONS)
                    
                    # Send reaction
                    await self.client(SendReactionRequest(
                        peer=message.chat_id,
                        msg_id=message.id,
                        reaction=[ReactionEmoji(emoticon=reaction)]
                    ))
                    
                    successful += 1
                    self.stats['reactions_sent'] += 1
                    
                    # Update status periodically
                    if (i + 1) % 5 == 0 and status_msg and not is_mix:
                        await status_msg.edit(f"✅ Reactions sent: {i + 1}/{count}")
                    
                    # Random delay for natural look
                    delay = random.uniform(0.5, 2)
                    await asyncio.sleep(delay)
                    
                except Exception as e:
                    failed += 1
                    self.stats['errors'] += 1
                    logger.error(f"Reaction error: {e}")
                    
                    # Longer delay after error
                    await asyncio.sleep(2)
            
            # Final status update
            if status_msg and not is_mix:
                if successful > 0:
                    await status_msg.edit(f"✅ **Complete!**\n✓ Successful: {successful}\n✗ Failed: {failed}")
                else:
                    await status_msg.edit(f"❌ **Failed!** All {failed} reactions failed.")
            
        finally:
            self.running = False
            
        logger.info(f"Reactions completed: {successful} successful, {failed} failed")
        return successful, failed
    
    async def generate_views(self, message, count, status_msg=None, is_mix=False):
        """Views generate karna (improved)"""
        self.running = True
        successful = 0
        failed = 0
        
        try:
            for i in range(count):
                if not self.running:
                    break
                    
                try:
                    # Get message to generate view
                    await self.client.get_messages(message.chat_id, ids=message.id)
                    
                    successful += 1
                    self.stats['views_generated'] += 1
                    
                    # Update status
                    if (i + 1) % 10 == 0 and status_msg and not is_mix:
                        await status_msg.edit(f"👁 Views generated: {i + 1}/{count}")
                    
                    # Random delay
                    delay = random.choice(VIEW_INTERVALS)
                    await asyncio.sleep(delay)
                    
                except Exception as e:
                    failed += 1
                    self.stats['errors'] += 1
                    logger.error(f"View error: {e}")
                    await asyncio.sleep(1)
            
            # Final update for pure view generation
            if status_msg and not is_mix:
                if successful > 0:
                    await status_msg.edit(f"✅ **Complete!**\n✓ Successful views: {successful}\n✗ Failed: {failed}")
                else:
                    await status_msg.edit(f"❌ **Failed!** All {failed} views failed.")
                    
        finally:
            self.running = False
            
        logger.info(f"Views completed: {successful} successful, {failed} failed")
        return successful, failed
    
    async def run(self):
        """Main bot loop"""
        try:
            await self.start()
            print("Bot is running. Press Ctrl+C to stop.")
            await self.client.run_until_disconnected()
        except KeyboardInterrupt:
            print("\n👋 Bot stopped by user!")
        except Exception as e:
            logger.error(f"Fatal error: {e}")
        finally:
            await self.client.disconnect()

# Bot chalana
if __name__ == '__main__':
    # Validate configuration
    if API_ID == 1234567 or API_HASH == 'your_api_hash_here' or BOT_TOKEN == 'your_bot_token_here':
        print("\n" + "!"*50)
        print("❌ ERROR: Please update API_ID, API_HASH, and BOT_TOKEN in the script!")
        print("!"*50)
        print("\nHow to get credentials:")
        print("1. Go to https://my.telegram.org")
        print("2. Login and create an app")
        print("3. Copy API ID and API Hash")
        print("4. Get Bot Token from @BotFather on Telegram")
        print("\nUpdate these lines in the script:")
        print("API_ID = 1234567  # Your API ID")
        print("API_HASH = 'your_api_hash_here'  # Your API Hash")
        print("BOT_TOKEN = 'your_bot_token_here'  # Your Bot Token")
        sys.exit(1)
    
    # Create and run bot
    bot = ReactionBot()
    
    try:
        asyncio.run(bot.run())
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
