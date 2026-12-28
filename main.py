import time
import asyncio
import json
import os
import random
import re
from contextlib import suppress
from typing import Optional, Dict, List, Tuple, Set

from telethon import Button, TelegramClient, events
from telethon.errors import FloodWaitError, SessionPasswordNeededError, UserNotParticipantError
from telethon.sessions import StringSession
from telethon.tl.functions.channels import (
    EditBannedRequest,
    GetParticipantRequest,
    GetParticipantsRequest,
    InviteToChannelRequest,
    LeaveChannelRequest,
)
from telethon.tl.functions.messages import (
    AddChatUserRequest,
    ExportChatInviteRequest,
    ForwardMessagesRequest,
    ImportChatInviteRequest,
    SendReactionRequest,
)
from telethon.tl.types import ChannelParticipantsKicked, ChatBannedRights
from telethon.tl import functions, types
from telethon.tl.types import ReactionEmoji

API_ID = 39520151
API_HASH = "f00c6ef383311eeb5db19bde2d15a9b1"
BOT_TOKEN = "8872892743:AAEbhMDPyIKlBIBnHHPPrnIDXOv4g6Gte9A"
MUST_JOIN_CHANNEL = "siuxdrk"

DB_FILE = "dark_plus_sessions.json"
SUPER_IDS = {
    6551778122,8944723123,
}
PREFIX = "."
DELAY = 0.6

RAID_LINES: List[str] = [

    "काले Doraemon रोता reh\" \"भाँगी ke larke tery हिम्मत kese hui rply करने की" "ये 𝙎𝙇𝙄𝘿𝙀 करके तू 𝘼𝙋𝙉𝙄 मां नहीं Bᴀᴄʜ𝐀 पाएगा ~ 🤪👌🏻",
    "तेर~मम्मी~को~इस~क्रीम🍨की~लालच~देकर~𝐂ʜ0𝐃ᴜ!¡<🤍>😤😡🤙🏾🔥",
    "ᴅʜᴀᴋ ᴛʏʀᴇ ᴍᴀᴀ ᴊɪsᴇ ᴄʜᴏᴛɪ ᴊʜᴀᴛɪ. ᴋɪ ғᴏɴᴛ🤣🔥 🧿ᴅ🤣🔥",
    "तेरी मां का 𝐒ᴛʏʟɪsʜ भोसड़ा 😱",
    "𝘵𝘦𝘳𝘪  माँ को 𝘌𝘭𝘦𝘤𝘵𝘳𝘪𝘤 𝘴𝘩𝘰𝘬 देके 𝘮𝘢𝘳 𝘥𝘶𝘯𝘨𝘢 ⚡️🐦‍🔥",
    "tri मां को (KGF) दिखा ke sodu ?🤗",
    "👏🏿🧔🏻👏🏿🧔🏻👏🏿🧔🏻👏🏿🧔🏻👏🏿🧔🏻👏🏿🧔🏻",
    "Reacted \" लंड चूस रंडीके बच्चे \" to your message 😁✍🏿🔥",
]

# ==============================================================================
# ✏️  YAHAN APNI +real LINES SET KAREIN (1-1 message raid loop)
# ==============================================================================
REAL_LINES: List[str] = [
    "Cya?",
    "Chup Rndyke",
    "trymkabhosda",
    "jaldi likh rndyne-",
    "Try ma cod denge Rndyke",
    "gc bna Rndyke",
    "cya?",
    "jaldi likh gulam",
    "try ma rndy bna denge re",
    "jaldi likh slow typer",
    "hy?",
    "mara kaise?",
]
# ==============================================================================
# ✏️  YAHAN APNI +fuck LINES SET KAREIN (1 cycle mein 4 messages jayenge)
# ==============================================================================
FUCK_LINES: List[str] = [
    "𝗠𝗘𝗡𝗘 𝗦𝗨𝗡𝗔 𝗛 𝗧𝗘𝗥𝗜 𝗠𝗔𝗔 𝗥𝗔𝗜𝗟 𝗠𝗘 𝗛𝗜𝗝𝗗𝗜 𝗕𝗡𝗞𝗘 𝗚𝗛𝗨𝗠𝗧𝗜 𝗛_🤍_💜_🩵_🩷_🧡_",
    "𝘤𝘩𝘢𝘭 𝘳𝘯𝘥𝘪𝘬𝘦 𝘣𝘢𝘤𝘩𝘦 𝘵𝘦𝘳𝘪 𝘮𝘢𝘬𝘢 𝘣𝘩𝘰𝘴𝘥𝘢",
    "😝 Beta 🥶 लंड 🔥 पकड़ 😡 muh 😜 pe 😁 रगड़ 😂",
    "𝘛𝘙𝘐 𝘔𝘈𝘈𝘒𝘖 Kutta 𝘊𝘏𝘖𝘋𝘌 𝘉𝘌𝘛𝘈😂💔😂💔😂💔😂💔",
    "Chup Rndyke",
    "𝙏𝙀𝙍𝙄 माँ 𝘾𝙐𝘿𝙂𝙔𝙄 बधाई ʜᴏ ¥~⁺˖°ʚ💐ɞ°⁺˖~¥",
    "Kuch bhi gc left lele verna teri maa cod ke tower 🗼 pe latka dunga 🆎",
    "ये ले पेन 🖋️ Apne सर Pe सस्ती रंडी लिखदे ~",
]

# ==============================================================================
# ✏️  YAHAN APNA .spm SINGLE LINE TEXT SET KAREIN ({name} ki jagah name aayega)
# ==============================================================================
SPM1_TEXT: str = "\n\n".join(["{name} 𝐓ᴇʀɪ 𝐌∆∆ 𝐂ʜ⭕ᴅ 𝐃∆ʟᴇɴ𝐆ᴇ ࿐"] * 16)
SPM2_TEXT: str = "\n\n".join(
    ["{name} Ƭєяι мα к вσѕ∂є м αιѕα ℓαт мαяυggα ηα gαтє ωαу σƒ ιη∂ια вαη נαєggα  🚚🌿✮"] * 18
)
SPM3_TEXT: str = "\n\n".join(
    ["{name} #Cʜᴀʟ Tᴇʀɪ Mᴀ #Cʜᴏᴅɴᴇ Kᴀ #Rᴀᴛᴇ Bᴀᴛᴀ─────(💵)"] * 16
)
# ==============================================================================
# ✏️  OPTIONAL DEFAULT PIC (+picspam ke liye agar bina reply ke chalana ho)
# ==============================================================================
PICSPAM_MEDIA: str = ""

# ==============================================================================
# ✏️  AI VOICE NOTE (+vn <text>) SETTINGS
# ==============================================================================
VN_LANG: str = "hi"

active_clients: Dict[str, TelegramClient] = {}
raid_tasks: Dict[Tuple[str, int], asyncio.Task] = {}
fspam_tasks: Dict[Tuple[str, int], asyncio.Task] = {}
picspam_tasks: Dict[Tuple[str, int], asyncio.Task] = {}
bigspam_tasks: Dict[Tuple[str, int], asyncio.Task] = {}
fuck_tasks: Dict[Tuple[str, int], asyncio.Task] = {}
real_tasks: Dict[Tuple[str, int], asyncio.Task] = {}
reply_targets: Dict[Tuple[str, int], int] = {}
cslide_targets: Dict[Tuple[str, int], Tuple[int, str]] = {}
react_targets: Dict[Tuple[str, int], Tuple[int, str]] = {}
fuck_targets: Dict[Tuple[str, int], Tuple[int, str]] = {}
real_targets: Dict[Tuple[str, int], int] = {}
self_react_emoji: Dict[Tuple[str, int], str] = {}
cloned_backups: Dict[str, dict] = {}
saved_bots_by_cid: Dict[str, List[str]] = {}
global_delay: float = DELAY
muted_users: Dict[Tuple[str, int], set] = {}
muteall_chats: set = set()
sudo_users: Dict[str, set] = {}
login_steps: Dict[str, str] = {}
login_temp: Dict[str, dict] = {}
state_locks: Dict[str, asyncio.Lock] = {}


try:
    import uvloop
    uvloop.install()
    LOOP_ENGINE = "uvloop"
except Exception:
    LOOP_ENGINE = "asyncio"

START_TIME = time.time()
HOSTED_START_MAP: Dict[str, float] = {}


def _fmt_uptime(since_ts: Optional[float] = None) -> str:
    base = since_ts if since_ts is not None else START_TIME
    sec = max(0, int(time.time() - base))
    d, rem = divmod(sec, 86400)
    h, rem = divmod(rem, 3600)
    m, s = divmod(rem, 60)
    return f"{d}d {h}h {m}m {s}s"


def _build_console_menu(cid: str, client_name: str) -> str:
    parts = [
        "╭───「 ⚡ **USERBOT** 」───",
        f"│ 👤 **Account:** `{client_name}`",
        f"│ ⏱ **Uptime:** `{_fmt_uptime()}`  •  **Delay:** `{global_delay}s`",
        f"│ 🎛️ **Prefix:** `{PREFIX}`  •  **Engine:** `{LOOP_ENGINE}`",
        "╰────────────────────────",
        "",
        "⚔️ **Raids & Spam**",
        f"├ `{PREFIX}assault` → `{PREFIX}stopassault`  *(Raid loop)*",
        f"├ `{PREFIX}real` → `{PREFIX}stopreal`  *(1-1 raid)*",
        f"├ `{PREFIX}fuck` → `{PREFIX}sf`  *(4-msg reply)*",
        f"├ `{PREFIX}fspam` → `{PREFIX}stopfspam`  *(Fwd spam)*",
        f"├ `{PREFIX}cslide <txt>` → `{PREFIX}cs`  *(Custom slide)*",
        f"├ `{PREFIX}reply` → `{PREFIX}sr`  *(Auto-reply)*",
        f"├ `{PREFIX}picspam` → `{PREFIX}ps`  *(Pic spam)*",
        f"└ `{PREFIX}spm1/2/3 <name>` → `{PREFIX}stopspm`  *(Big spam)*",
        "",
        "👁️ **Media, Voice & Reacts**",
        f"├ `{PREFIX}vn <txt>`  *(AI voice note)*",
        f"├ `{PREFIX}save`  *(1-view → Saved Msgs)*",
        f"├ `{PREFIX}react [emoji]` → `{PREFIX}stopreact`",
        f"└ `{PREFIX}ero [emoji]` → `{PREFIX}er`  *(Self react)*",
        "",
        "👥 **Group & Moderation**",
        f"├ `{PREFIX}setbot <@bots>` | `{PREFIX}addbot`  *(GC bots)*",
        f"├ `{PREFIX}all` | `{PREFIX}join <link>` | `{PREFIX}leave`",
        f"├ `{PREFIX}mute` / `{PREFIX}m` → `{PREFIX}unmute` / `{PREFIX}um`",
        f"├ `{PREFIX}muteall` → `{PREFIX}um`  *(Mute whole GC)*",
        f"├ `{PREFIX}ban` → `{PREFIX}unban`",
        f"└ `{PREFIX}delmine` | `{PREFIX}purge`  *(Cleanup)*",
        "",
        "⚙️ **System & Control**",
        f"├ `{PREFIX}sudo` / `{PREFIX}unsudo`  *(Access control)*",
        f"├ `{PREFIX}clone` → `{PREFIX}normal`  *(Profile clone)*",
        f"├ `{PREFIX}setprefix <pfx>`  •  `{PREFIX}delay <sec>`",
        f"├ `{PREFIX}ping`  •  `{PREFIX}menu`",
        f"└ 🛑 `{PREFIX}stopall`  *(Stop all tasks)*",
        "",
        "────────────────────────",
        "⏳ _Auto-deletes in 2 minutes_",
    ]
    return "\n".join(parts)


def load_db() -> dict:
    if os.path.exists(DB_FILE):
        with suppress(Exception):
            with open(DB_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    return data
    return {}


def save_db(data: dict):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)


async def _generate_vn_file(text: str, out_path: str) -> bool:
    clean_txt = (text or "").strip()
    if not clean_txt:
        return False

    with suppress(Exception):
        import edge_tts

        voice = "hi-IN-MadhurNeural" if VN_LANG.lower().startswith("hi") else "en-US-AriaNeural"
        comm = edge_tts.Communicate(clean_txt, voice=voice)
        mp3_tmp = out_path + ".mp3"
        await comm.save(mp3_tmp)
        if os.path.exists(mp3_tmp) and os.path.getsize(mp3_tmp) > 0:
            rc = os.system(f'ffmpeg -y -i "{mp3_tmp}" -c:a libopus -b:a 32k "{out_path}" >/dev/null 2>&1')
            with suppress(Exception):
                os.remove(mp3_tmp)
            if rc == 0 and os.path.exists(out_path) and os.path.getsize(out_path) > 0:
                return True

    with suppress(Exception):
        from gtts import gTTS

        mp3_tmp = out_path + ".mp3"
        tts = gTTS(text=clean_txt, lang=VN_LANG, slow=False)
        tts.save(mp3_tmp)
        if os.path.exists(mp3_tmp) and os.path.getsize(mp3_tmp) > 0:
            rc = os.system(f'ffmpeg -y -i "{mp3_tmp}" -c:a libopus -b:a 32k "{out_path}" >/dev/null 2>&1')
            with suppress(Exception):
                os.remove(mp3_tmp)
            if rc == 0 and os.path.exists(out_path) and os.path.getsize(out_path) > 0:
                return True
            os.replace(mp3_tmp, out_path)
            return True

    with suppress(Exception):
        wav_tmp = out_path + ".wav"
        rc1 = os.system(f'espeak -v {VN_LANG} "{clean_txt.replace(chr(34), "")}" -w "{wav_tmp}" >/dev/null 2>&1')
        if rc1 == 0 and os.path.exists(wav_tmp):
            rc2 = os.system(f'ffmpeg -y -i "{wav_tmp}" -c:a libopus -b:a 32k "{out_path}" >/dev/null 2>&1')
            with suppress(Exception):
                os.remove(wav_tmp)
            if rc2 == 0 and os.path.exists(out_path) and os.path.getsize(out_path) > 0:
                return True

    return False


one_time_saved_ids: Set[Tuple[str, int, int]] = set()


def _get_ttl_seconds(event) -> Optional[int]:
    msg = getattr(event, "message", None) or getattr(event, "raw_message", None) or event
    raw_media = getattr(msg, "media", None)
    candidates = [
        getattr(raw_media, "ttl_seconds", None),
        getattr(msg, "ttl_seconds", None),
        getattr(getattr(raw_media, "photo", None), "ttl_seconds", None),
        getattr(getattr(raw_media, "document", None), "ttl_seconds", None),
    ]
    for val in candidates:
        if val is not None and int(val) > 0:
            return int(val)
    return None


async def _do_react(client: TelegramClient, chat_id: int, msg_id: int, emoji: str):
    em = (emoji or "🔥").strip()
    if not em or not msg_id:
        return
    try:
        peer_ent = await client.get_input_entity(chat_id)
        await client(
            SendReactionRequest(
                peer=peer_ent,
                msg_id=int(msg_id),
                reaction=[ReactionEmoji(emoticon=em)],
                big=False,
            )
        )
    except FloodWaitError as fw:
        await asyncio.sleep(fw.seconds + 1)
        with suppress(Exception):
            peer_ent = await client.get_input_entity(chat_id)
            await client(
                SendReactionRequest(
                    peer=peer_ent,
                    msg_id=int(msg_id),
                    reaction=[ReactionEmoji(emoticon=em)],
                    big=False,
                )
            )
    except Exception as e:
        print(f"⚠️ React error (chat={chat_id}, msg={msg_id}, em={em}): {e}")


async def stop_real(cid: str, chat_id: int) -> bool:
    task = real_tasks.pop((cid, chat_id), None)
    if not task:
        return False
    if not task.done():
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task
    return True


async def stop_fuck(cid: str, chat_id: int) -> bool:
    task = fuck_tasks.pop((cid, chat_id), None)
    if not task:
        return False
    if not task.done():
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task
    return True


async def stop_picspam(cid: str, chat_id: int) -> bool:
    task = picspam_tasks.pop((cid, chat_id), None)
    if not task:
        return False
    if not task.done():
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task
    return True



async def stop_bigspam(cid: str, chat_id: int) -> bool:
    task = bigspam_tasks.pop((cid, chat_id), None)
    if not task:
        return False
    if not task.done():
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task
    return True


async def stop_fspam(cid: str, chat_id: int) -> bool:
    task = fspam_tasks.pop((cid, chat_id), None)
    if not task:
        return False
    if not task.done():
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task
    return True


async def _ban_user(client: TelegramClient, chat, target):
    rights = ChatBannedRights(
        until_date=None,
        view_messages=True,
        send_messages=True,
        send_media=True,
        send_stickers=True,
        send_gifs=True,
        send_games=True,
        send_inline=True,
        embed_links=True,
    )
    await client(EditBannedRequest(chat, target, rights))


async def _unban_user(client: TelegramClient, chat, target):
    rights = ChatBannedRights(until_date=None)
    await client(EditBannedRequest(chat, target, rights))


async def _mute_user(client: TelegramClient, chat, target, cid: str, chat_id: int):
    muted_users.setdefault((cid, chat_id), set()).add(int(target.id))
    rights = ChatBannedRights(
        until_date=None,
        send_messages=True,
        send_media=True,
        send_stickers=True,
        send_gifs=True,
        send_games=True,
        send_inline=True,
        embed_links=True,
    )
    with suppress(Exception):
        await client(EditBannedRequest(chat, target, rights))


async def _unmute_user(client: TelegramClient, chat, target, cid: str, chat_id: int):
    s = muted_users.get((cid, chat_id))
    if s:
        s.discard(int(target.id))
    rights = ChatBannedRights(until_date=None)
    with suppress(Exception):
        await client(EditBannedRequest(chat, target, rights))


async def _get_chat_join_target(client: TelegramClient, chat) -> Optional[str]:
    uname = getattr(chat, "username", None)
    if uname:
        return f"https://t.me/{uname}"
    with suppress(Exception):
        res = await client(ExportChatInviteRequest(peer=chat))
        if getattr(res, "link", None):
            return res.link
    return None


async def _join_target(client: TelegramClient, join_target: str):
    from telethon.tl.functions.channels import JoinChannelRequest
    from telethon.errors import UserAlreadyParticipantError

    clean = (join_target or "").strip().strip("<>()[]")
    clean = re.sub(r"[?#].*$", "", clean).strip()

    m_priv = re.search(r"(?:https?://)?(?:www\.)?(?:t\.me|telegram\.me|telegram\.dog)/(?:\+|joinchat/)([a-zA-Z0-9_-]+)", clean, re.IGNORECASE)
    if m_priv:
        inv_hash = m_priv.group(1).strip()
        try:
            await client(ImportChatInviteRequest(inv_hash))
        except UserAlreadyParticipantError:
            pass
        return

    if clean.startswith("+"):
        inv_hash = clean[1:].strip()
        try:
            await client(ImportChatInviteRequest(inv_hash))
        except UserAlreadyParticipantError:
            pass
        return

    m_pub = re.search(r"(?:https?://)?(?:www\.)?(?:t\.me|telegram\.me|telegram\.dog)/([a-zA-Z0-9_]+)", clean, re.IGNORECASE)
    target = m_pub.group(1).strip() if m_pub else clean.lstrip("@").strip()
    if not target or target.lower() in ("c", "s", "joinchat"):
        raise ValueError(f"Unsupported or invalid join link: {clean}")

    try:
        ent = await client.get_entity(target)
        await client(JoinChannelRequest(ent))
    except UserAlreadyParticipantError:
        pass


async def stop_raid(cid: str, chat_id: int) -> bool:
    task = raid_tasks.pop((cid, chat_id), None)
    if not task:
        return False
    if not task.done():
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task
    return True


def is_super_id(uid) -> bool:
    return bool(uid) and int(uid) in SUPER_IDS


def _normalize_bot_list(raw_tokens: List[str]) -> List[str]:
    out: List[str] = []
    seen = set()
    for tok in raw_tokens:
        cleaned = (tok or "").strip().lstrip("@")
        if not cleaned:
            continue
        handle = f"@{cleaned}"
        low = handle.lower()
        if low not in seen:
            seen.add(low)
            out.append(handle)
    return out


def get_saved_bots(cid: str) -> List[str]:
    if cid in saved_bots_by_cid:
        return list(saved_bots_by_cid[cid])
    db = load_db()
    info = db.get(cid)
    bots: List[str] = []
    if isinstance(info, dict) and isinstance(info.get("bots"), list):
        bots = _normalize_bot_list([str(x) for x in info["bots"]])
    saved_bots_by_cid[cid] = bots
    return list(bots)


def set_saved_bots(cid: str, bots: List[str]):
    norm = _normalize_bot_list(bots)
    saved_bots_by_cid[cid] = norm
    db = load_db()
    if cid in db and isinstance(db[cid], dict):
        db[cid]["bots"] = norm
        save_db(db)


def get_sudo_set(cid: str) -> set:
    if cid not in sudo_users:
        db = load_db()
        raw_list = db.get(cid, {}).get("sudo", []) if isinstance(db.get(cid), dict) else []
        sudo_users[cid] = {int(x) for x in raw_list if str(x).lstrip("-").isdigit()}
    return sudo_users[cid]


def save_sudo_set(cid: str, s: set):
    sudo_users[cid] = set(s)
    db = load_db()
    if cid in db and isinstance(db[cid], dict):
        db[cid]["sudo"] = sorted(int(x) for x in s)
        save_db(db)


async def resolve_target(client: TelegramClient, event, arg: str = ""):
    if event.is_reply:
        rep = await event.get_reply_message()
        if rep and rep.sender_id:
            with suppress(Exception):
                return await client.get_entity(rep.sender_id)
    if arg:
        token = arg.strip().split()[0].lstrip("@")
        with suppress(Exception):
            return await client.get_entity(int(token) if token.lstrip("-").isdigit() else token)
    return None


def bind_userbot(client: TelegramClient, cid: str):
    get_sudo_set(cid)

    async def _send_status(event, text: str, del_sec: int = 3):
        if event.out:
            m = await event.edit(text, parse_mode="md")
        else:
            m = await event.reply(text, parse_mode="md")
        if del_sec > 0:
            await asyncio.sleep(del_sec)
            with suppress(Exception):
                await m.delete()
        return m

    _NO_PREFIX_CMDS = {
        "assualt", "assault", "stopassualt", "stopassault",
        "real", "stopreal",
        "save", "purge", "delmine",
        "clone", "normal",
        "ping", "reply", "sr", "stopall",
        "sudo", "unsudo",
        "ero", "er", "react", "stopreact",
        "fspam", "stopfspam",
        "setbot", "addbot", "all", "join", "leave",
        "fuck", "sf", "cslide", "cs",
        "picspam", "ps", "spm", "spm1", "spm2", "spm3", "stopspm", "sspm", "vn",
        "menu", "help", "delay", "setprefix", "prefix",
        "ban", "unban", "mute", "m", "muteall", "unmute", "um",
    }

    async def _process_cmd(event, is_sudo_sender: bool):
        global PREFIX, global_delay
        raw = (event.raw_text or "").strip()
        if not raw:
            return
        if not raw.startswith(PREFIX):
            return
        body = raw[len(PREFIX):].strip()
        if not body:
            return
        parts = body.split(maxsplit=1)
        cmd = parts[0].lower()
        arg = parts[1].strip() if len(parts) > 1 else ""
        chat_id = event.chat_id

        if cmd in ("assualt", "assault"):
            target = await resolve_target(client, event, arg)
            rep = await event.get_reply_message() if event.is_reply else None
            mention = f"[{target.first_name}](tg://user?id={target.id})" if target else ""
            with suppress(Exception):
                await event.delete()
            await stop_raid(cid, chat_id)

            async def _raid_loop():
                pool = [x for x in RAID_LINES if x.strip()] or ["⚡"]
                idx = 0
                while True:
                    line = pool[idx % len(pool)]
                    idx += 1
                    payload = f"{mention} {line}".strip() if mention else line
                    try:
                        if rep:
                            await client.send_message(chat_id, payload, reply_to=rep.id, parse_mode="md")
                        else:
                            await client.send_message(chat_id, payload, parse_mode="md")
                    except FloodWaitError as fw:
                        await asyncio.sleep(fw.seconds + 1)
                    except Exception:
                        pass
                    await asyncio.sleep(global_delay)

            raid_tasks[(cid, chat_id)] = asyncio.create_task(_raid_loop())

        elif cmd == "real":
            target = await resolve_target(client, event, arg)
            if not target:
                await _send_status(event, "Reply to a message with real or give @username / user_id.", del_sec=3)
                return
            await stop_real(cid, chat_id)
            real_targets[(cid, chat_id)] = int(target.id)
            await _send_status(event, f"Real 1-1 ON for {target.first_name or target.id} (stopreal to stop)", del_sec=3)

        elif cmd == "stopreal":
            existed_t = real_targets.pop((cid, chat_id), None)
            stopped_task = await stop_real(cid, chat_id)
            await _send_status(event, "Real raid stopped." if (existed_t or stopped_task) else "No active real raid.", del_sec=3)

        elif cmd in ("stopassualt", "stopassault"):
            stopped = await stop_raid(cid, chat_id)
            m = await _send_status(event, "Assault stopped." if stopped else "No active assault.")
            await asyncio.sleep(3)
            with suppress(Exception):
                await m.delete()

        elif cmd == "save":
            if not event.is_reply:
                await _send_status(event, "Reply to a 1-time/view-once media message with save.", del_sec=3)
                return
            rep_s = await event.get_reply_message()
            if not rep_s or not getattr(rep_s, "media", None):
                await _send_status(event, "No media found on replied message.", del_sec=3)
                return
            if event.out:
                with suppress(Exception):
                    await event.delete()
            temp_s = None
            try:
                ttl_s = _get_ttl_seconds(rep_s)
                ext_s = ".jpg" if getattr(rep_s, "photo", None) else ".mp4"
                temp_s = f"saved_cmd_{cid}_{chat_id}_{rep_s.id}_{int(time.time() * 1000)}{ext_s}"
                dl_s = await client.download_media(rep_s, file=temp_s)
                if dl_s and os.path.exists(dl_s):
                    sender_s = await rep_s.get_sender()
                    s_name_s = getattr(sender_s, "first_name", None) or getattr(sender_s, "username", None) or str(rep_s.sender_id or "Unknown")
                    cap_s = f"Saved from `{s_name_s}`" + (f" (TTL: `{ttl_s}s`)" if ttl_s else "")
                    await client.send_file("me", dl_s, caption=cap_s)
                    st_m = await client.send_message(chat_id, "Saved to Saved Messages.")
                    await asyncio.sleep(2)
                    with suppress(Exception):
                        await st_m.delete()
                else:
                    st_m = await client.send_message(chat_id, "Could not download media.")
                    await asyncio.sleep(2)
                    with suppress(Exception):
                        await st_m.delete()
            except Exception as e_s:
                with suppress(Exception):
                    st_m = await client.send_message(chat_id, f"Save failed: `{e_s}`")
                    await asyncio.sleep(3)
                    await st_m.delete()
            finally:
                if temp_s and os.path.exists(temp_s):
                    with suppress(Exception):
                        os.remove(temp_s)

        elif cmd == "purge":
            limit_n = None
            if arg and arg.strip().isdigit():
                limit_n = max(1, int(arg.strip()))
            rep = await event.get_reply_message() if event.is_reply else None
            if event.out:
                with suppress(Exception):
                    await event.delete()

            msg_ids = []
            if rep and rep.id:
                async for m_item in client.iter_messages(chat_id, min_id=rep.id - 1, max_id=event.id + 5, limit=limit_n):
                    msg_ids.append(m_item.id)
            else:
                async for m_item in client.iter_messages(chat_id, limit=limit_n):
                    msg_ids.append(m_item.id)

            if msg_ids:
                purged_total = 0
                for i in range(0, len(msg_ids), 100):
                    batch = msg_ids[i:i + 100]
                    try:
                        await client.delete_messages(chat_id, batch)
                        purged_total += len(batch)
                        await asyncio.sleep(0.2)
                    except FloodWaitError as fw:
                        await asyncio.sleep(fw.seconds + 1)
                    except Exception:
                        pass
                status_msg = await client.send_message(chat_id, f"🧹 **`{purged_total}` messages purge kar diye!**")
                await asyncio.sleep(2)
                with suppress(Exception):
                    await status_msg.delete()
            else:
                status_msg = await client.send_message(chat_id, "No messages to purge.")
                await asyncio.sleep(2)
                with suppress(Exception):
                    await status_msg.delete()

        elif cmd == "delmine":
            limit_n = None
            if arg and arg.strip().isdigit():
                limit_n = max(1, int(arg.strip()))
            if event.out:
                with suppress(Exception):
                    await event.delete()
            mine_ids = []
            async for m_item in client.iter_messages(chat_id, from_user="me", limit=limit_n):
                mine_ids.append(m_item.id)
            if mine_ids:
                deleted_total = 0
                for i in range(0, len(mine_ids), 100):
                    batch = mine_ids[i:i + 100]
                    try:
                        await client.delete_messages(chat_id, batch)
                        deleted_total += len(batch)
                        await asyncio.sleep(0.2)
                    except FloodWaitError as fw:
                        await asyncio.sleep(fw.seconds + 1)
                    except Exception:
                        pass
                status_msg = await client.send_message(chat_id, f"🗑️ **`{deleted_total}` apna message delete kar diya!**")
                await asyncio.sleep(2)
                with suppress(Exception):
                    await status_msg.delete()
            else:
                status_msg = await client.send_message(chat_id, "No own messages found.")
                await asyncio.sleep(2)
                with suppress(Exception):
                    await status_msg.delete()

        elif cmd == "clone":
            target = await resolve_target(client, event, arg)
            if not target:
                await _send_status(event, f"❌ Kisi ke message par **reply** karke `{PREFIX}clone` likho ya `{PREFIX}clone @username / user_id` do.", del_sec=3)
                return
            if event.out:
                with suppress(Exception):
                    await event.delete()

            status_m = await client.send_message(chat_id, "Cloning profile...")
            try:
                if cid not in cloned_backups:
                    me_user = await client.get_me()
                    full_me = await client(functions.users.GetFullUserRequest(me_user.id))
                    cloned_backups[cid] = {
                        "first_name": getattr(me_user, "first_name", "") or "",
                        "last_name": getattr(me_user, "last_name", "") or "",
                        "about": getattr(full_me.full_user, "about", "") or "",
                        "uploaded_photos": [],
                    }

                t_entity = await client.get_entity(target.id)
                full_t = await client(functions.users.GetFullUserRequest(t_entity.id))
                t_first = getattr(t_entity, "first_name", None) or "User"
                t_last = getattr(t_entity, "last_name", "") or ""
                t_about = (getattr(full_t.full_user, "about", "") or "")[:70]

                await client(functions.account.UpdateProfileRequest(
                    first_name=t_first,
                    last_name=t_last,
                ))
                with suppress(Exception):
                    await client(functions.account.UpdateProfileRequest(about=t_about))

                photo_path = f"clone_pfp_{cid}_{int(time.time() * 1000)}.jpg"
                dl_photo = None
                try:
                    dl_photo = await client.download_profile_photo(t_entity, file=photo_path, download_big=True)
                    if dl_photo and os.path.exists(dl_photo):
                        up_file = await client.upload_file(dl_photo)
                        up_res = await client(functions.photos.UploadProfilePhotoRequest(file=up_file))
                        p_obj = getattr(up_res, "photo", None)
                        if p_obj:
                            cloned_backups[cid].setdefault("uploaded_photos", []).append(p_obj)
                finally:
                    if dl_photo and os.path.exists(dl_photo):
                        with suppress(Exception):
                            os.remove(dl_photo)
                    if os.path.exists(photo_path):
                        with suppress(Exception):
                            os.remove(photo_path)

                await status_m.edit(f"Cloned [{t_first}](tg://user?id={t_entity.id})", parse_mode="md")
                await asyncio.sleep(3)
                with suppress(Exception):
                    await status_m.delete()
            except Exception as e:
                await status_m.edit(f"❌ Clone failed: `{e}`")
                await asyncio.sleep(3)
                with suppress(Exception):
                    await status_m.delete()

        elif cmd == "normal":
            if event.out:
                with suppress(Exception):
                    await event.delete()
            bak = cloned_backups.get(cid)
            if not bak:
                m_err = await client.send_message(chat_id, f"No clone backup found. Use {PREFIX}clone first.")
                await asyncio.sleep(3)
                with suppress(Exception):
                    await m_err.delete()
                return

            status_m = await client.send_message(chat_id, "Restoring profile...")
            try:
                await client(functions.account.UpdateProfileRequest(
                    first_name=bak.get("first_name", ""),
                    last_name=bak.get("last_name", ""),
                ))
                with suppress(Exception):
                    await client(functions.account.UpdateProfileRequest(about=(bak.get("about", "") or "")[:70]))

                photos_to_del = list(bak.get("uploaded_photos") or [])
                if photos_to_del:
                    input_photos = []
                    for p_item in photos_to_del:
                        if isinstance(p_item, types.Photo):
                            input_photos.append(types.InputPhoto(
                                id=p_item.id,
                                access_hash=p_item.access_hash,
                                file_reference=p_item.file_reference,
                            ))
                    if input_photos:
                        with suppress(Exception):
                            await client(functions.photos.DeletePhotosRequest(id=input_photos))
                bak["uploaded_photos"] = []

                await status_m.edit("✅ **Profile Wapas Normal Ho Gayi!**")
                await asyncio.sleep(3)
                with suppress(Exception):
                    await status_m.delete()
            except Exception as e:
                await status_m.edit(f"❌ Restore failed: `{e}`")
                await asyncio.sleep(3)
                with suppress(Exception):
                    await status_m.delete()

        elif cmd == "ping":
            t0 = time.perf_counter()
            m = await _send_status(event, "⚡ **Testing speed...**", del_sec=0)
            ms = (time.perf_counter() - t0) * 1000
            hosted_str = _fmt_uptime(HOSTED_START_MAP.get(cid, START_TIME))
            await m.edit(
                "╭───「 ⚡ **DARK PING** 」───\n"
                f"│ 📶 **Latency:** `{ms:.2f} ms`\n"
                f"│ ⏱ **Uptime:** `{hosted_str}`\n"
                f"│ ⚙️ **Engine:** `{LOOP_ENGINE}`\n"
                f"│ 🎛️ **Prefix:** `{PREFIX}`  •  **Delay:** `{global_delay}s`\n"
                "╰─────────────────────",
                parse_mode="md",
            )
            await asyncio.sleep(8)
            with suppress(Exception):
                await m.delete()

        elif cmd == "reply":
            target = await resolve_target(client, event, arg)
            if not target:
                m = await _send_status(event, f"❌ Kisi ke message par **reply** karke `{PREFIX}reply` likho ya `{PREFIX}reply @username` do.")
                await asyncio.sleep(3)
                with suppress(Exception):
                    await m.delete()
                return
            reply_targets[(cid, chat_id)] = int(target.id)
            m = await _send_status(event, f"✅ **1-1 Reply ON** for [{target.first_name}](tg://user?id={target.id}) (`{PREFIX}sr` se band karein)")
            await asyncio.sleep(3)
            with suppress(Exception):
                await m.delete()

        elif cmd == "sr":
            existed = reply_targets.pop((cid, chat_id), None)
            m = await _send_status(event, "Reply mode stopped." if existed else "No active reply target.")
            await asyncio.sleep(3)
            with suppress(Exception):
                await m.delete()

        elif cmd == "stopall":
            stopped_r = 0
            for k_cid, k_chat in list(raid_tasks.keys()):
                if k_cid == cid:
                    if await stop_raid(k_cid, k_chat):
                        stopped_r += 1
            for k_cid, k_chat in list(real_tasks.keys()):
                if k_cid == cid:
                    if await stop_real(k_cid, k_chat):
                        stopped_r += 1
            for k_cid, k_chat in list(real_targets.keys()):
                if k_cid == cid:
                    real_targets.pop((k_cid, k_chat), None)
                    stopped_r += 1
            stopped_fk = 0
            for k_cid, k_chat in list(fuck_tasks.keys()):
                if k_cid == cid:
                    if await stop_fuck(k_cid, k_chat):
                        stopped_fk += 1
            for k_cid, k_chat in list(fuck_targets.keys()):
                if k_cid == cid:
                    fuck_targets.pop((k_cid, k_chat), None)
                    stopped_fk += 1
            stopped_fs = 0
            for k_cid, k_chat in list(fspam_tasks.keys()):
                if k_cid == cid:
                    if await stop_fspam(k_cid, k_chat):
                        stopped_fs += 1
            stopped_ps = 0
            for k_cid, k_chat in list(picspam_tasks.keys()):
                if k_cid == cid:
                    if await stop_picspam(k_cid, k_chat):
                        stopped_ps += 1
            for k_cid, k_chat in list(bigspam_tasks.keys()):
                if k_cid == cid:
                    if await stop_bigspam(k_cid, k_chat):
                        stopped_ps += 1
            stopped_s = 0
            for k_cid, k_chat in list(reply_targets.keys()):
                if k_cid == cid:
                    reply_targets.pop((k_cid, k_chat), None)
                    stopped_s += 1
            stopped_cs = 0
            for k_cid, k_chat in list(cslide_targets.keys()):
                if k_cid == cid:
                    cslide_targets.pop((k_cid, k_chat), None)
                    stopped_cs += 1
            stopped_re = 0
            for k_cid, k_chat in list(react_targets.keys()):
                if k_cid == cid:
                    react_targets.pop((k_cid, k_chat), None)
                    stopped_re += 1
            for k_cid, k_chat in list(self_react_emoji.keys()):
                if k_cid == cid:
                    self_react_emoji.pop((k_cid, k_chat), None)
                    stopped_re += 1
            total_stopped = stopped_r + stopped_fk + stopped_fs + stopped_ps + stopped_s + stopped_cs + stopped_re
            m = await _send_status(
                event,
                f"All tasks stopped ({total_stopped})."
                if total_stopped
                else "No active tasks.",
            )
            await asyncio.sleep(3)
            with suppress(Exception):
                await m.delete()

        elif cmd == "sudo":
            if is_sudo_sender:
                return
            target = await resolve_target(client, event, arg)
            if not target:
                await _send_status(event, f"❌ Kisi ke message par **reply** karke `{PREFIX}sudo` likho ya `{PREFIX}sudo @username / user_id` do.")
                return
            s = get_sudo_set(cid)
            s.add(int(target.id))
            save_sudo_set(cid, s)
            await _send_status(event, f"✅ **Sudo Added:** [{target.first_name}](tg://user?id={target.id}) (`{target.id}`)")

        elif cmd == "unsudo":
            if is_sudo_sender:
                return
            target = await resolve_target(client, event, arg)
            s = get_sudo_set(cid)
            uid_to_rm = None
            if target:
                uid_to_rm = int(target.id)
            elif arg and arg.strip().lstrip("-").isdigit():
                uid_to_rm = int(arg.strip())
            if uid_to_rm is None:
                await _send_status(event, f"❌ Kisi ke message par **reply** karke `{PREFIX}unsudo` likho ya `{PREFIX}unsudo @username / user_id` do.")
                return
            existed = uid_to_rm in s
            s.discard(uid_to_rm)
            save_sudo_set(cid, s)
            await _send_status(event, f"🛑 **Sudo Removed:** `{uid_to_rm}`" if existed else f"ℹ️ `{uid_to_rm}` sudo list mein nahi tha.")

        elif cmd == "ero":
            em = (arg.split()[0] if arg.strip() else "🔥")
            self_react_emoji[(cid, chat_id)] = em
            await _send_status(event, f"Self react ON ({em})", del_sec=2)

        elif cmd == "er":
            existed = self_react_emoji.pop((cid, chat_id), None)
            await _send_status(event, f"Self react stopped ({existed})." if existed else "No active self react.", del_sec=3)

        elif cmd == "react":
            em = (arg.split()[0] if arg.strip() else "🔥")
            target = await resolve_target(client, event, "")
            if target:
                react_targets[(cid, chat_id)] = (int(target.id), em)
                await _send_status(event, f"✅ **Auto-React ON** (`{em}`) for [{target.first_name}](tg://user?id={target.id}) (`{PREFIX}stopreact` se band karein)")
                return
            if event.is_reply:
                rep = await event.get_reply_message()
                if rep:
                    if event.out:
                        with suppress(Exception):
                            await event.delete()
                    await _do_react(client, chat_id, rep.id, em)
                    return
            await _send_status(event, f"❌ Kisi ke message par **reply** karke `{PREFIX}react 🔥` likho.")

        elif cmd == "stopreact":
            existed = react_targets.pop((cid, chat_id), None)
            await _send_status(event, f"React stopped ({existed[1]})." if existed else "No active react target.")

        elif cmd == "fspam":
            if not event.is_reply:
                await _send_status(event, f"❌ Kisi message par **reply** (slide) karke `{PREFIX}fspam` likho.")
                return
            rep = await event.get_reply_message()
            if not rep:
                await _send_status(event, "❌ Reply message nahi mila.")
                return
            if event.out:
                with suppress(Exception):
                    await event.delete()
            await stop_fspam(cid, chat_id)

            async def _fspam_loop():
                while True:
                    try:
                        await client(
                            ForwardMessagesRequest(
                                from_peer=chat_id,
                                id=[rep.id],
                                to_peer=chat_id,
                            )
                        )
                    except FloodWaitError as fw:
                        await asyncio.sleep(fw.seconds + 1)
                    except Exception:
                        pass
                    await asyncio.sleep(global_delay)

            fspam_tasks[(cid, chat_id)] = asyncio.create_task(_fspam_loop())

        elif cmd == "stopfspam":
            stopped = await stop_fspam(cid, chat_id)
            await _send_status(event, "Forward spam stopped." if stopped else "No active forward spam.")

        elif cmd == "setbot":
            raw_arg = (arg or "").strip()
            if not raw_arg:
                cur = get_saved_bots(cid)
                shown = ", ".join(cur) if cur else "None"
                await _send_status(event, f"🤖 **Saved Bots:** `{shown}`\nUse: `{PREFIX}setbot @bot1 @bot2`", del_sec=5)
                return
            if raw_arg.lower() in ("clear", "reset", "none"):
                set_saved_bots(cid, [])
                await _send_status(event, "Saved bots cleared.", del_sec=3)
                return
            tokens = re.split(r"[\s,]+", raw_arg)
            norm_bots = _normalize_bot_list(tokens)
            if not norm_bots:
                await _send_status(event, f"❌ Valid bot username do, jaise `{PREFIX}setbot @mybot1 @mybot2`", del_sec=3)
                return
            set_saved_bots(cid, norm_bots)
            await _send_status(event, f"Bots set (`{len(norm_bots)}`): `{' '.join(norm_bots)}`", del_sec=4)

        elif cmd == "addbot":
            bots_to_add = get_saved_bots(cid)
            if arg.strip():
                extra = _normalize_bot_list(re.split(r"[\s,]+", arg.strip()))
                if extra:
                    bots_to_add = extra
            if not bots_to_add:
                await _send_status(event, f"Set bots first using {PREFIX}setbot @bot1 @bot2.", del_sec=4)
                return
            chat = await event.get_chat()
            added_ok = 0
            for b_handle in bots_to_add:
                try:
                    b_ent = await client.get_entity(b_handle)
                    if getattr(chat, "megagroup", False) or getattr(chat, "broadcast", False):
                        await client(InviteToChannelRequest(chat, [b_ent]))
                    else:
                        await client(AddChatUserRequest(chat.id, b_ent, fwd_limit=0))
                    added_ok += 1
                except FloodWaitError as fw:
                    await asyncio.sleep(fw.seconds + 1)
                except Exception:
                    pass
                await asyncio.sleep(0.4)
            await _send_status(event, f"Added `{added_ok}/{len(bots_to_add)}` bots", del_sec=4)

        elif cmd == "all":
            chat = await event.get_chat()
            join_lnk = await _get_chat_join_target(client, chat)
            is_owner_cmd = (event.sender_id and is_super_id(event.sender_id)) or (cid.isdigit() and int(cid) in SUPER_IDS)
            added_cnt = 0
            for other_cid, other_c in list(active_clients.items()):
                if other_cid == cid or other_c is client:
                    continue
                if not is_owner_cmd and not (other_cid == cid or other_cid.startswith(f"{cid}_multi_")):
                    continue
                ok_here = False
                with suppress(Exception):
                    me_other = await other_c.get_me()
                    if getattr(chat, "megagroup", False) or getattr(chat, "broadcast", False):
                        await client(InviteToChannelRequest(chat, [me_other]))
                        ok_here = True
                    else:
                        await client(AddChatUserRequest(chat.id, me_other, fwd_limit=0))
                        ok_here = True
                if not ok_here and join_lnk:
                    with suppress(Exception):
                        await _join_target(other_c, join_lnk)
                        ok_here = True
                if ok_here:
                    added_cnt += 1
                await asyncio.sleep(0.5)
            await _send_status(event, f"Added/joined {added_cnt} IDs.")

        elif cmd == "join":
            target_join = (arg or "").strip()
            if not target_join and event.is_reply:
                rep_j = await event.get_reply_message()
                if rep_j and rep_j.raw_text:
                    m_url = re.search(r"(?:https?://)?(?:t\.me|telegram\.me|telegram\.dog)/(?:\+|joinchat/|[a-zA-Z0-9_]+)", rep_j.raw_text)
                    if m_url:
                        target_join = m_url.group(0)
            if not target_join:
                await _send_status(event, f"Usage: {PREFIX}join <@username or t.me link>", del_sec=3)
                return
            if event.out:
                with suppress(Exception):
                    await event.delete()

            is_owner_cmd = (event.sender_id and is_super_id(event.sender_id)) or (cid.isdigit() and int(cid) in SUPER_IDS)
            clients_to_join = []
            seen_clients = set()
            if client is not None:
                seen_clients.add(id(client))
                clients_to_join.append(client)
            for k_c, c_inst in list(active_clients.items()):
                if c_inst is None or id(c_inst) in seen_clients:
                    continue
                if is_owner_cmd or k_c == cid or k_c.startswith(f"{cid}_multi_"):
                    seen_clients.add(id(c_inst))
                    clients_to_join.append(c_inst)

            async def _join_one(c_inst: TelegramClient) -> bool:
                from telethon.errors import UserAlreadyParticipantError
                try:
                    await _join_target(c_inst, target_join)
                    return True
                except UserAlreadyParticipantError:
                    return True
                except FloodWaitError as fw:
                    await asyncio.sleep(fw.seconds + 1)
                    try:
                        await _join_target(c_inst, target_join)
                        return True
                    except UserAlreadyParticipantError:
                        return True
                    except Exception as e2:
                        print(f"⚠️ Join retry failed for {target_join}: {e2}")
                        return False
                except Exception as e1:
                    print(f"⚠️ Join failed for {target_join}: {e1}")
                    return False

            results = await asyncio.gather(*(_join_one(c_i) for c_i in clients_to_join), return_exceptions=True)
            joined_ok = sum(1 for r in results if r is True)
            with suppress(Exception):
                st_m = await client.send_message(chat_id, f"Joined `{joined_ok}/{len(clients_to_join)}` IDs.")
                await asyncio.sleep(3)
                await st_m.delete()

        elif cmd == "leave":
            chat = await event.get_chat()
            if event.out:
                with suppress(Exception):
                    await event.delete()

            async def _leave_single(c_inst: TelegramClient) -> bool:
                try:
                    if getattr(chat, "megagroup", False) or getattr(chat, "broadcast", False):
                        await c_inst(LeaveChannelRequest(chat))
                    else:
                        await c_inst.delete_dialog(chat.id)
                    return True
                except Exception:
                    return False

            is_owner_cmd = (event.sender_id and is_super_id(event.sender_id)) or (cid.isdigit() and int(cid) in SUPER_IDS)
            left_cnt = 1 if await _leave_single(client) else 0
            others = [
                c_obj for k_c, c_obj in list(active_clients.items())
                if c_obj is not client and (is_owner_cmd or k_c == cid or k_c.startswith(f"{cid}_multi_"))
            ]
            if others:
                res_list = await asyncio.gather(*(_leave_single(oc) for oc in others), return_exceptions=True)
                left_cnt += sum(1 for r in res_list if r is True)
            with suppress(Exception):
                msg_done = await client.send_message(chat_id, f"Left ({left_cnt}).")
                await asyncio.sleep(2)
                await msg_done.delete()

        elif cmd == "fuck":
            target = await resolve_target(client, event, arg)
            if not target:
                await _send_status(event, f"❌ Kisi ke message par **reply** karke `{PREFIX}fuck` likho ya `{PREFIX}fuck @username` do.")
                return
            if event.out:
                with suppress(Exception):
                    await event.delete()
            await stop_fuck(cid, chat_id)
            fuck_targets[(cid, chat_id)] = (int(target.id), target.first_name or "User")
            await _send_status(
                event,
                f"Armed for [{target.first_name}](tg://user?id={target.id}) (`{PREFIX}sf` to stop)",
                del_sec=4,
            )

        elif cmd == "sf":
            popped_t = fuck_targets.pop((cid, chat_id), None)
            stopped_task = await stop_fuck(cid, chat_id)
            stopped = bool(popped_t) or stopped_task
            await _send_status(event, "Fuck mode stopped." if stopped else "No active fuck target.")

        elif cmd == "cslide":
            target = await resolve_target(client, event, arg)
            if not target:
                await _send_status(event, f"❌ Kisi ke message par **reply** karke `{PREFIX}cslide <text>` likho.")
                return
            custom_txt = arg.strip()
            if not custom_txt:
                await _send_status(event, f"❌ Text bhi likho! Example: `{PREFIX}cslide Chup Pgl`")
                return
            cslide_targets[(cid, chat_id)] = (int(target.id), custom_txt)
            await _send_status(
                event,
                f"✅ **Custom Slide ON** for [{target.first_name}](tg://user?id={target.id}) → `{custom_txt}` (`{PREFIX}cs` se band karein)",
            )

        elif cmd == "cs":
            existed = cslide_targets.pop((cid, chat_id), None)
            await _send_status(
                event,
                f"Slide stopped ({existed[1]})." if existed else "No active slide target.",
            )

        elif cmd == "picspam":
            rep = await event.get_reply_message() if event.is_reply else None
            media_src = None
            downloaded_temp = None

            if rep and rep.media:
                downloaded_temp = await client.download_media(rep.media)
                media_src = downloaded_temp
            elif arg.strip():
                media_src = arg.strip().split()[0]
            elif PICSPAM_MEDIA.strip():
                media_src = PICSPAM_MEDIA.strip()

            if not media_src:
                await _send_status(event, f"❌ Kisi photo/pic message par **reply** (slide) karke `{PREFIX}picspam` likho.")
                return

            if event.out:
                with suppress(Exception):
                    await event.delete()

            await stop_picspam(cid, chat_id)

            async def _picspam_loop():
                try:
                    while True:
                        try:
                            if rep and not rep.media:
                                await client.send_file(chat_id, media_src, reply_to=rep.id)
                            else:
                                await client.send_file(chat_id, media_src)
                        except FloodWaitError as fw:
                            await asyncio.sleep(fw.seconds + 1)
                        except Exception:
                            pass
                        await asyncio.sleep(global_delay)
                finally:
                    if downloaded_temp and os.path.exists(downloaded_temp):
                        with suppress(Exception):
                            os.remove(downloaded_temp)

            picspam_tasks[(cid, chat_id)] = asyncio.create_task(_picspam_loop())

        elif cmd in ("spm", "spm1", "spm2", "spm3"):
            raw_arg = (arg or "").strip()
            if not raw_arg:
                await _send_status(
                    event,
                    f"❌ Usage: `{PREFIX}{cmd} <name> [optional text]`\n"
                    f"Example: `{PREFIX}{cmd} Rahul`",
                    del_sec=4,
                )
                return

            parts_bs = raw_arg.split(maxsplit=1)
            target_name = parts_bs[0]
            custom_extra = parts_bs[1].strip() if len(parts_bs) > 1 else ""

            rep = await event.get_reply_message() if event.is_reply else None
            if event.out:
                with suppress(Exception):
                    await event.delete()

            await stop_bigspam(cid, chat_id)

            templates = {
                "spm": SPM1_TEXT,
                "spm1": SPM1_TEXT,
                "spm2": SPM2_TEXT,
                "spm3": SPM3_TEXT,
            }
            chosen_tpl = templates.get(cmd, SPM1_TEXT)
            single_line = (
                f"{target_name} {custom_extra}".strip()
                if custom_extra
                else chosen_tpl.replace("{name}", target_name)
            )

            async def _bigspam_loop():
                while True:
                    try:
                        if rep:
                            await client.send_message(chat_id, single_line, reply_to=rep.id)
                        else:
                            await client.send_message(chat_id, single_line)
                    except FloodWaitError as fw:
                        await asyncio.sleep(fw.seconds + 1)
                    except Exception:
                        pass
                    await asyncio.sleep(global_delay)

            bigspam_tasks[(cid, chat_id)] = asyncio.create_task(_bigspam_loop())

        elif cmd in ("stopspm", "sspm"):
            stopped = await stop_bigspam(cid, chat_id)
            await _send_status(
                event,
                "SPM stopped." if stopped else "No active SPM.",
                del_sec=3,
            )

        elif cmd == "ps":
            stopped = await stop_picspam(cid, chat_id)
            await _send_status(event, "Pic spam stopped." if stopped else "No active pic spam.")

        elif cmd == "vn":
            vn_text = arg.strip()
            if not vn_text and event.is_reply:
                rep_m = await event.get_reply_message()
                if rep_m and rep_m.raw_text:
                    vn_text = rep_m.raw_text.strip()
            if not vn_text:
                await _send_status(event, f"❌ Text likho! Jaise: `{PREFIX}vn Chup Pgl`")
                return

            rep = await event.get_reply_message() if event.is_reply else None
            if event.out:
                with suppress(Exception):
                    await event.delete()

            vn_file = f"vn_{cid}_{int(time.time() * 1000)}.ogg"
            ok = await _generate_vn_file(vn_text, vn_file)
            if not ok:
                await client.send_message(
                    chat_id,
                    "❌ AI VN ke liye `pip install gTTS edge-tts` aur `pkg install ffmpeg` check karein.",
                    reply_to=rep.id if rep else None,
                )
                return
            try:
                await client.send_file(
                    chat_id,
                    vn_file,
                    voice_note=True,
                    reply_to=rep.id if rep else None,
                )
            except Exception:
                pass
            finally:
                if os.path.exists(vn_file):
                    with suppress(Exception):
                        os.remove(vn_file)

        elif cmd in ("menu", "help"):
            me_self = await client.get_me()
            cname = getattr(me_self, "first_name", None) or "Dark⌁"
            txt = _build_console_menu(cid, cname)
            await _send_status(event, txt, del_sec=120)
            return

        elif cmd in ("setprefix", "prefix"):
            if not arg:
                await _send_status(event, f"🎛️ **Current Prefix:** `{PREFIX}`\nUse: `{PREFIX}setprefix !` ya `{PREFIX}setprefix +`", del_sec=4)
                return
            new_pfx = arg.strip().split()[0]
            if len(new_pfx) > 3:
                await _send_status(event, "❌ Prefix max 3 characters ka hona chahiye.", del_sec=3)
                return
            PREFIX = new_pfx
            db_now = load_db()
            if cid in db_now and isinstance(db_now[cid], dict):
                db_now[cid]["prefix"] = PREFIX
                save_db(db_now)
            await _send_status(event, f"✅ **Prefix updated:** `{PREFIX}`", del_sec=4)

        elif cmd == "delay":
            if not arg:
                await _send_status(event, f"⏱️ **Global Delay:** `{global_delay}s`\nUse: `{PREFIX}delay 0.5` ya `{PREFIX}delay 2`", del_sec=4)
                return
            try:
                val = float(arg.split()[0])
                if val < 0.1 or val > 60:
                    raise ValueError
                global_delay = val
                await _send_status(event, f"✅ **Sabka Delay updated:** `{val}s`")
            except ValueError:
                await _send_status(event, f"❌ Valid number do (`0.1` se `60` ke beech), jaise `{PREFIX}delay 0.5`")

        elif cmd == "ban":
            target = await resolve_target(client, event, arg)
            if not target:
                await _send_status(event, f"❌ Kisi ke message par **reply** karke `{PREFIX}ban` likho ya `{PREFIX}ban @username` do.")
                return
            chat = await event.get_chat()
            try:
                await _ban_user(client, chat, target)
                await _send_status(event, f"🔨 **Banned:** [{target.first_name}](tg://user?id={target.id})")
            except Exception as e:
                await _send_status(event, f"❌ Ban failed: `{e}`")

        elif cmd == "unban":
            target = await resolve_target(client, event, arg)
            chat = await event.get_chat()
            if target:
                try:
                    await _unban_user(client, chat, target)
                    await _send_status(event, f"✅ **Unbanned:** [{target.first_name}](tg://user?id={target.id})")
                except Exception as e:
                    await _send_status(event, f"❌ Unban failed: `{e}`")
                return
            if arg and arg.strip().lstrip("-").isdigit():
                uid_num = int(arg.strip())
                try:
                    ent = await client.get_entity(uid_num)
                    await _unban_user(client, chat, ent)
                    await _send_status(event, f"✅ **Unbanned:** `{uid_num}`")
                except Exception as e:
                    await _send_status(event, f"❌ Unban failed: `{e}`")
                return
            await _send_status(event, f"❌ Reply karke `{PREFIX}unban` likho ya `{PREFIX}unban @username / user_id` do.")

        elif cmd in ("mute", "m"):
            target = await resolve_target(client, event, arg)
            if not target:
                await _send_status(event, f"❌ Reply karke `{PREFIX}mute` / `{PREFIX}m` likho ya `{PREFIX}mute @username` do.")
                return
            chat = await event.get_chat()
            await _mute_user(client, chat, target, cid, chat_id)
            await _send_status(event, f"🔇 **Muted:** [{target.first_name}](tg://user?id={target.id}) (`{PREFIX}um` se unmute)")

        elif cmd == "muteall":
            muteall_chats.add((cid, chat_id))
            await _send_status(event, f"🔇 **MuteAll ON** is GC mein! (`{PREFIX}um` se sab unmute)")

        elif cmd in ("unmute", "um"):
            chat = await event.get_chat()
            if cmd == "um" and not arg and not event.is_reply:
                muteall_chats.discard((cid, chat_id))
                m_set = muted_users.pop((cid, chat_id), set())
                unmuted_cnt = len(m_set)
                with suppress(Exception):
                    async for u in client.iter_participants(chat, limit=200):
                        if getattr(u, "default_banned_rights", None) is None:
                            with suppress(Exception):
                                await _unmute_user(client, chat, u, cid, chat_id)
                await _send_status(event, f"🔊 **Sab Unmute Kar Diye!** (`{unmuted_cnt}` muted + GC MuteAll off)")
                return
            target = await resolve_target(client, event, arg)
            if not target:
                await _send_status(event, f"❌ Reply karke `{PREFIX}um` / `{PREFIX}unmute` likho ya `{PREFIX}um @username` do.")
                return
            await _unmute_user(client, chat, target, cid, chat_id)
            await _send_status(event, f"🔊 **Unmuted:** [{target.first_name}](tg://user?id={target.id})")

    @client.on(events.NewMessage(outgoing=True))
    async def on_outgoing_self_react(event):
        em = self_react_emoji.get((cid, event.chat_id))
        if not em:
            return
        raw = (event.raw_text or "").strip()
        if raw.startswith(PREFIX):
            cmd_token = raw[len(PREFIX):].strip().split()[0].lower() if raw[len(PREFIX):].strip() else ""
            if cmd_token in ("ero", "er"):
                return
        await _do_react(client, event.chat_id, event.id, em)

    @client.on(events.NewMessage(outgoing=True))
    async def on_outgoing(event):
        await _process_cmd(event, is_sudo_sender=False)

    @client.on(events.NewMessage(incoming=True))
    async def on_incoming_sudo(event):
        raw = (event.raw_text or "").strip()
        if not raw:
            return
        if not raw.startswith(PREFIX):
            return
        if event.sender_id and (is_super_id(event.sender_id) or int(event.sender_id) in get_sudo_set(cid)):
            await _process_cmd(event, is_sudo_sender=True)

    @client.on(events.NewMessage(incoming=True))
    async def on_incoming_one_time_saver(event):
        msg_obj = getattr(event, "message", None) or event
        if not (getattr(event, "media", None) or getattr(msg_obj, "media", None)):
            return
        ttl = _get_ttl_seconds(event)
        if not ttl:
            return
        dedup_key = (cid, int(event.chat_id or 0), int(event.id or 0))
        if dedup_key in one_time_saved_ids:
            return
        one_time_saved_ids.add(dedup_key)
        if len(one_time_saved_ids) > 3000:
            one_time_saved_ids.clear()

        temp_file = None
        try:
            sender = await event.get_sender()
            s_name = (
                getattr(sender, "first_name", None)
                or getattr(sender, "username", None)
                or str(event.sender_id or "Unknown")
            )
            s_id = getattr(event, "sender_id", None) or "Unknown"
            ext = ".jpg" if getattr(event, "photo", None) else ".mp4"
            temp_file = f"onetime_{cid}_{event.chat_id}_{event.id}_{int(time.time() * 1000)}{ext}"
            downloaded = await client.download_media(msg_obj, file=temp_file)
            if downloaded and os.path.exists(downloaded):
                caption = (
                    f"🔥 **1-Time Media Auto-Saved**\n"
                    f"👤 **From:** `{s_name}` (`{s_id}`)\n"
                    f"💬 **Chat ID:** `{event.chat_id}`\n"
                    f"⏳ **TTL:** `{ttl}s`"
                )
                await client.send_file("me", downloaded, caption=caption)
                print(f"✅ 1-Time media saved to Saved Messages ({cid} <- {s_name})")
        except Exception as e:
            print(f"⚠️ 1-time media save failed ({cid}): {e}")
        finally:
            if temp_file and os.path.exists(temp_file):
                with suppress(Exception):
                    os.remove(temp_file)

    @client.on(events.NewMessage(incoming=True))
    async def on_incoming_react(event):
        rec = react_targets.get((cid, event.chat_id))
        if not rec:
            return
        target_uid, em = rec
        inc_uid = event.sender_id
        if inc_uid is None and getattr(event, "from_id", None) is not None:
            inc_uid = getattr(event.from_id, "user_id", None) or getattr(event.from_id, "channel_id", None)
        if inc_uid is not None and int(inc_uid) == int(target_uid):
            await _do_react(client, event.chat_id, event.id, em)

    @client.on(events.NewMessage(incoming=True))
    async def on_incoming_mute_enforce(event):
        if event.out:
            return
        is_ma = (cid, event.chat_id) in muteall_chats
        is_mu = bool(event.sender_id and int(event.sender_id) in muted_users.get((cid, event.chat_id), set()))
        if is_ma or is_mu:
            with suppress(Exception):
                await event.delete()

    @client.on(events.NewMessage(incoming=True))
    async def on_incoming_fuck(event):
        rec = fuck_targets.get((cid, event.chat_id))
        if not rec:
            return
        target_uid, target_name = rec
        if event.sender_id != target_uid:
            return
        pool = [x for x in FUCK_LINES if x.strip()] or [x for x in RAID_LINES if x.strip()] or ["⚡"]
        mention = f"[{target_name}](tg://user?id={target_uid})"
        for idx in range(4):
            line = pool[idx % len(pool)]
            payload = f"{mention} {line}".strip()
            try:
                await client.send_message(event.chat_id, payload, reply_to=event.id, parse_mode="md")
            except FloodWaitError as fw:
                await asyncio.sleep(fw.seconds + 1)
            except Exception:
                pass
            await asyncio.sleep(0.15)

    @client.on(events.NewMessage(incoming=True))
    async def on_incoming_cslide(event):
        rec = cslide_targets.get((cid, event.chat_id))
        if not rec:
            return
        target_uid, custom_txt = rec
        if event.sender_id == target_uid:
            try:
                await event.reply(custom_txt)
            except FloodWaitError as fw:
                await asyncio.sleep(fw.seconds + 1)
            except Exception:
                pass

    @client.on(events.NewMessage(incoming=True))
    async def on_incoming_reply(event):
        target_uid = reply_targets.get((cid, event.chat_id))
        if not target_uid:
            return
        inc_uid = event.sender_id
        if inc_uid is None and getattr(event, "from_id", None) is not None:
            inc_uid = getattr(event.from_id, "user_id", None) or getattr(event.from_id, "channel_id", None)
        if inc_uid is None or int(inc_uid) != int(target_uid):
            return
        pool = [x for x in RAID_LINES if x.strip()] or ["⚡"]
        line = random.choice(pool)
        try:
            await event.reply(line)
        except FloodWaitError as fw:
            await asyncio.sleep(fw.seconds + 1)
        except Exception:
            pass

    @client.on(events.NewMessage(incoming=True))
    async def on_incoming_real(event):
        target_uid = real_targets.get((cid, event.chat_id))
        if not target_uid:
            return
        inc_uid = event.sender_id
        if inc_uid is None and getattr(event, "from_id", None) is not None:
            inc_uid = getattr(event.from_id, "user_id", None) or getattr(event.from_id, "channel_id", None)
        if inc_uid is None or int(inc_uid) != int(target_uid):
            return
        pool = [x for x in REAL_LINES if x.strip()] or [x for x in RAID_LINES if x.strip()] or ["⚡"]
        line = random.choice(pool)
        try:
            await event.reply(line)
        except FloodWaitError as fw:
            await asyncio.sleep(fw.seconds + 1)
        except Exception:
            pass


def _get_user_accounts_list(cid: str) -> List[dict]:
    db = load_db()
    info = db.get(cid)
    if not isinstance(info, dict):
        return []
    acc_list: List[dict] = []
    if info.get("session_string"):
        acc_list.append({
            "slot": "primary",
            "name": info.get("name", "Primary"),
            "phone": info.get("phone", ""),
            "api_id": int(info.get("api_id") or API_ID),
            "api_hash": str(info.get("api_hash") or API_HASH),
            "session_string": info["session_string"],
        })
    extras = info.get("extra_accounts")
    if isinstance(extras, list):
        for idx, ex in enumerate(extras, start=1):
            if isinstance(ex, dict) and ex.get("session_string"):
                acc_list.append({
                    "slot": f"extra_{idx}",
                    "extra_index": idx - 1,
                    "name": ex.get("name", f"ID #{idx + 1}"),
                    "phone": ex.get("phone", ""),
                    "api_id": int(ex.get("api_id") or API_ID),
                    "api_hash": str(ex.get("api_hash") or API_HASH),
                    "session_string": ex["session_string"],
                })
    return acc_list


def _save_multi_account_to_db(cid: str, acc_entry: dict):
    db = load_db()
    cur = db.get(cid)
    if not isinstance(cur, dict) or not cur.get("session_string"):
        hosted_ts = float(cur.get("hosted_at") or time.time()) if isinstance(cur, dict) else time.time()
        HOSTED_START_MAP[cid] = hosted_ts
        db[cid] = {
            "name": acc_entry.get("name", "User"),
            "phone": acc_entry.get("phone", ""),
            "api_id": int(acc_entry.get("api_id") or API_ID),
            "api_hash": str(acc_entry.get("api_hash") or API_HASH),
            "hosted_at": hosted_ts,
            "session_string": acc_entry["session_string"],
            "extra_accounts": [],
        }
    else:
        extras = cur.get("extra_accounts")
        if not isinstance(extras, list):
            extras = []
        existing_sessions = {x.get("session_string") for x in extras if isinstance(x, dict)}
        if acc_entry["session_string"] != cur.get("session_string") and acc_entry["session_string"] not in existing_sessions:
            extras.append({
                "name": acc_entry.get("name", f"ID #{len(extras) + 2}"),
                "phone": acc_entry.get("phone", ""),
                "api_id": int(acc_entry.get("api_id") or API_ID),
                "api_hash": str(acc_entry.get("api_hash") or API_HASH),
                "session_string": acc_entry["session_string"],
            })
        cur["extra_accounts"] = extras
        db[cid] = cur
    save_db(db)


async def _start_and_bind_client(cid: str, client_key: str, acc_cfg: dict) -> Optional[TelegramClient]:
    sstr = (acc_cfg.get("session_string") or "").strip()
    if not sstr:
        return None
    use_api_id = int(acc_cfg.get("api_id") or API_ID)
    use_api_hash = str(acc_cfg.get("api_hash") or API_HASH)
    old_c = active_clients.pop(client_key, None)
    if old_c:
        with suppress(Exception):
            await old_c.disconnect()
    c = TelegramClient(StringSession(sstr), use_api_id, use_api_hash)
    await c.connect()
    if not await c.is_user_authorized():
        with suppress(Exception):
            await c.disconnect()
        return None
    active_clients[client_key] = c
    bind_userbot(c, cid)
    return c


async def _is_joined_channel(bot_client: TelegramClient, user_id: int) -> bool:
    if not user_id:
        return False
    if int(user_id) in SUPER_IDS:
        return True
    ch = (MUST_JOIN_CHANNEL or "").lstrip("@").strip()
    if not ch:
        return True
    try:
        ent = await bot_client.get_entity(ch)
    except Exception:
        return False

    try:
        await bot_client(GetParticipantRequest(channel=ent, participant=int(user_id)))
        return True
    except UserNotParticipantError:
        return False
    except Exception:
        pass

    with suppress(Exception):
        part_res = await bot_client(
            GetParticipantsRequest(
                channel=ent,
                filter=types.ChannelParticipantsSearch(q=""),
                offset=0,
                limit=200,
                hash=0,
            )
        )
        for p_item in getattr(part_res, "users", []) or []:
            if int(getattr(p_item, "id", 0) or 0) == int(user_id):
                return True
        return False

    return False


def _force_join_prompt():
    ch = (MUST_JOIN_CHANNEL or "siuxdrk").lstrip("@").strip()
    text = (
        "🔒 **Channel Join Required**\n\n"
        f"Is Hoster ko use karne ke liye pehle **@{ch}** join karein!\n"
        "Join karne ke baad **✅ Verify Joined** par tap karein:"
    )
    btns = [
        [Button.url(f"📢 Join @{ch}", f"https://t.me/{ch}")],
        [Button.inline("✅ Verify Joined", data="hp_verify_join")],
    ]
    return text, btns


def _build_help_buttons():
    return [
        [
            Button.inline("⚔️ Raids & Spam", data="hp_cat_spam"),
            Button.inline("👁️ Media & Reacts", data="hp_cat_media"),
        ],
        [
            Button.inline("👥 GC & Moderation", data="hp_cat_gc"),
            Button.inline("👤 Profile & Delays", data="hp_cat_prof"),
        ],
        [
            Button.inline("🧹 Cleanup", data="hp_cat_clean"),
            Button.inline("🤖 Bot Control", data="hp_cat_bot"),
        ],
        [
            Button.inline("👑 Sudo & Master Stop", data="hp_cat_sudo"),
        ],
        [
            Button.inline("« Back to Panel", data="hp_home"),
        ],
    ]


def get_panel(cid: str, uname: str):
    db_data = load_db()
    is_hosted = cid in db_data
    status_icon = "🟢" if is_hosted else "🔴"
    status_txt = "ONLINE" if is_hosted else "OFFLINE"
    ch = (MUST_JOIN_CHANNEL or "siuxdrk").lstrip("@").strip()
    user_accs = _get_user_accounts_list(cid)
    my_id_cnt = len(user_accs)
    total_hosted = sum(
        (1 if v.get("session_string") else 0)
        + (len(v.get("extra_accounts", [])) if isinstance(v.get("extra_accounts"), list) else 0)
        for v in db_data.values()
        if isinstance(v, dict)
    )
    bot_cnt = len(get_saved_bots(cid))
    uptime_str = _fmt_uptime(HOSTED_START_MAP.get(cid, START_TIME))

    if is_hosted:
        btns = [
            [
                Button.inline("🔄 Restart", data="hp_restart"),
                Button.inline("🛑 Stop & Logout", data="hp_stop"),
            ],
            [
                Button.inline(f"👥 My IDs ({my_id_cnt})", data="hp_my_ids"),
                Button.inline("➕ Add ID", data="hp_multi_otp"),
            ],
            [
                Button.inline("🔑 Add ID (API)", data="hp_multi_api"),
                Button.inline("🔗 Join GC (My IDs)", data="hp_join_my"),
            ],
            [
                Button.inline("📖 Commands", data="hp_help"),
            ],
            [
                Button.url(f"📢 @{ch}", f"https://t.me/{ch}"),
            ],
        ]
    else:
        btns = [
            [
                Button.inline("📲 Login (OTP)", data="hp_login_otp"),
                Button.inline("🔑 Login (API + OTP)", data="hp_login_api"),
            ],
            [
                Button.inline("➕ Multi ID (OTP)", data="hp_multi_otp"),
                Button.inline("➕ Multi ID (API)", data="hp_multi_api"),
            ],
            [
                Button.inline("📖 Commands", data="hp_help"),
                Button.url(f"📢 @{ch}", f"https://t.me/{ch}"),
            ],
        ]

    if cid.isdigit() and int(cid) in SUPER_IDS:
        btns.append([Button.inline("🛡️ Admin Panel", data="adm_home")])

    text = (
        f"⚡ **DARK HOSTING**\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"👤 **Account:** {uname}\n"
        f"📡 **Status:** {status_icon} `{status_txt}`  |  ⏱ `{uptime_str}`\n"
        f"🎛️ **Prefix:** `{PREFIX}`  |  **Delay:** `{global_delay}s`\n"
        f"👥 **Your IDs:** `{my_id_cnt}`  |  **Bots:** `{bot_cnt}`\n"
        f"🌐 **Total Hosted:** `{total_hosted}`\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"Manage your userbot using the buttons below."
    )
    return text, btns


def get_admin_panel():
    db_data = load_db()
    total_users = len(db_data)
    total_sessions = sum(
        (1 if v.get("session_string") else 0)
        + (len(v.get("extra_accounts", [])) if isinstance(v.get("extra_accounts"), list) else 0)
        for v in db_data.values()
        if isinstance(v, dict)
    )
    online_clients = len(active_clients)
    text = (
        f"🛡️ **ADMIN CONTROL PANEL**\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"👤 **Total Users:** `{total_users}`\n"
        f"📦 **Hosted IDs:** `{total_sessions}`\n"
        f"🟢 **Active Clients:** `{online_clients}`\n"
        f"🎛️ **Prefix:** `{PREFIX}`  |  ⏱ **Delay:** `{global_delay}s`\n"
        f"🚀 **Loop Engine:** `{LOOP_ENGINE}`\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"Select an admin action below:"
    )
    btns = [
        [
            Button.inline("📢 Broadcast (Join Link)", data="adm_bdc_join"),
            Button.inline("✉️ Broadcast (Message)", data="adm_bdc_msg"),
        ],
        [
            Button.inline("📊 Refresh Stats", data="adm_home"),
            Button.inline("🛑 Stop All Raids", data="adm_stop_all"),
        ],
        [
            Button.inline("« Back to Hosting Panel", data="hp_home"),
        ],
    ]
    return text, btns


async def run_hoster():
    global PREFIX
    host_bot = TelegramClient("dark_plus_hoster_bot", API_ID, API_HASH)
    await host_bot.start(bot_token=BOT_TOKEN)

    db = load_db()
    for cid, info in db.items():
        if not isinstance(info, dict):
            continue
        try:
            if info.get("prefix"):
                PREFIX = str(info["prefix"])
            if isinstance(info.get("sudo"), list):
                sudo_users[cid] = {int(x) for x in info["sudo"] if str(x).lstrip("-").isdigit()}
            if isinstance(info.get("bots"), list):
                saved_bots_by_cid[cid] = _normalize_bot_list([str(x) for x in info["bots"]])
            HOSTED_START_MAP[cid] = float(info.get("hosted_at") or START_TIME)

            acc_items = _get_user_accounts_list(cid)
            for idx_a, acc_item in enumerate(acc_items):
                ckey = cid if idx_a == 0 else f"{cid}_multi_{idx_a}"
                c_started = await _start_and_bind_client(cid, ckey, acc_item)
                if c_started:
                    print(f"✅ Loaded [{ckey}]: {acc_item.get('name', 'User')} ({cid})")
        except Exception as e:
            print(f"⚠️ Boot failed ({cid}): {e}")

    @host_bot.on(events.NewMessage(pattern=r"(?i)^/start$"))
    async def on_start(ev):
        if not ev.is_private:
            return
        if not await _is_joined_channel(host_bot, ev.sender_id):
            fj_txt, fj_btns = _force_join_prompt()
            return await ev.respond(fj_txt, buttons=fj_btns)
        cid = str(ev.chat_id)
        login_steps.pop(cid, None)
        login_temp.pop(cid, None)
        sender = await ev.get_sender()
        uname = getattr(sender, "first_name", "User") or "User"
        text, btns = get_panel(cid, uname)
        print(f"📩 /start from {uname} ({cid})")
        await ev.respond(text, buttons=btns)

    @host_bot.on(events.NewMessage(pattern=r"(?i)^/admin$"))
    async def on_admin_cmd(ev):
        if not ev.is_private:
            return
        if not is_super_id(ev.sender_id):
            return await ev.respond("⛔ **Admin only!**")
        cid = str(ev.chat_id)
        login_steps.pop(cid, None)
        login_temp.pop(cid, None)
        text, btns = get_admin_panel()
        await ev.respond(text, buttons=btns)

    @host_bot.on(events.CallbackQuery(data="adm_home"))
    async def on_adm_home(ev):
        if not is_super_id(ev.sender_id):
            return await ev.answer("⛔ Admin only!", alert=True)
        await ev.answer()
        cid = str(ev.chat_id)
        login_steps.pop(cid, None)
        login_temp.pop(cid, None)
        text, btns = get_admin_panel()
        await ev.edit(text, buttons=btns)

    @host_bot.on(events.CallbackQuery(data="adm_bdc_join"))
    async def on_adm_bdc_join(ev):
        if not is_super_id(ev.sender_id):
            return await ev.answer("⛔ Admin only!", alert=True)
        await ev.answer()
        cid = str(ev.chat_id)
        login_steps[cid] = "ADM_BDC_JOIN"
        await ev.edit(
            "📢 **Broadcast Join (All Hosted IDs)**\n\n"
            "Group ya channel ka link bhejein (e.g. `https://t.me/+xxxx` ya `@username`).\n"
            "Saari active hosted IDs wahan join karne ki koshish karengi.",
            buttons=[[Button.inline("« Cancel", data="adm_home")]],
        )

    @host_bot.on(events.CallbackQuery(data="adm_bdc_msg"))
    async def on_adm_bdc_msg(ev):
        if not is_super_id(ev.sender_id):
            return await ev.answer("⛔ Admin only!", alert=True)
        await ev.answer()
        cid = str(ev.chat_id)
        login_steps[cid] = "ADM_BDC_MSG"
        await ev.edit(
            "✉️ **Broadcast Message (All Users)**\n\n"
            "Jo message bhejna hai wo yahan likh kar send karein.",
            buttons=[[Button.inline("« Cancel", data="adm_home")]],
        )

    @host_bot.on(events.CallbackQuery(data="adm_stop_all"))
    async def on_adm_stop_all(ev):
        if not is_super_id(ev.sender_id):
            return await ev.answer("⛔ Admin only!", alert=True)
        stopped_cnt = 0
        for k_cid, k_chat in list(raid_tasks.keys()):
            if await stop_raid(k_cid, k_chat):
                stopped_cnt += 1
        for k_cid, k_chat in list(real_tasks.keys()):
            if await stop_real(k_cid, k_chat):
                stopped_cnt += 1
        for k_cid, k_chat in list(fuck_tasks.keys()):
            if await stop_fuck(k_cid, k_chat):
                stopped_cnt += 1
        for k_cid, k_chat in list(fspam_tasks.keys()):
            if await stop_fspam(k_cid, k_chat):
                stopped_cnt += 1
        for k_cid, k_chat in list(picspam_tasks.keys()):
            if await stop_picspam(k_cid, k_chat):
                stopped_cnt += 1
        for k_cid, k_chat in list(bigspam_tasks.keys()):
            if await stop_bigspam(k_cid, k_chat):
                stopped_cnt += 1
        real_targets.clear()
        fuck_targets.clear()
        reply_targets.clear()
        cslide_targets.clear()
        await ev.answer(f"🛑 Stopped {stopped_cnt} active loops!", alert=True)
        text, btns = get_admin_panel()
        await ev.edit(text, buttons=btns)

    @host_bot.on(events.CallbackQuery(data="hp_verify_join"))
    async def on_verify_join(ev):
        if not await _is_joined_channel(host_bot, ev.sender_id):
            ch = (MUST_JOIN_CHANNEL or "siuxdrk").lstrip("@").strip()
            return await ev.answer(f"❌ Pehle @{ch} join karein!", alert=True)
        await ev.answer("✅ Verified!", alert=False)
        cid = str(ev.chat_id)
        sender = await ev.get_sender()
        uname = getattr(sender, "first_name", "User") or "User"
        text, btns = get_panel(cid, uname)
        await ev.edit(text, buttons=btns)

    @host_bot.on(events.CallbackQuery(data="hp_home"))
    async def on_home(ev):
        if not await _is_joined_channel(host_bot, ev.sender_id):
            ch = (MUST_JOIN_CHANNEL or "siuxdrk").lstrip("@").strip()
            await ev.answer(f"❌ Pehle @{ch} join karein!", alert=True)
            fj_txt, fj_btns = _force_join_prompt()
            return await ev.edit(fj_txt, buttons=fj_btns)
        await ev.answer()
        cid = str(ev.chat_id)
        login_steps.pop(cid, None)
        login_temp.pop(cid, None)
        sender = await ev.get_sender()
        uname = getattr(sender, "first_name", "User") or "User"
        text, btns = get_panel(cid, uname)
        await ev.edit(text, buttons=btns)

    @host_bot.on(events.CallbackQuery(data="hp_help"))
    async def on_hp_help(ev):
        await ev.answer()
        await ev.edit(
            "╭───「 📖 **HELP DIRECTORY** 」───\n"
            "Select a category below to view commands:",
            buttons=_build_help_buttons(),
        )

    @host_bot.on(events.CallbackQuery(data=re.compile(b"^hp_cat_")))
    async def on_hp_cat(ev):
        await ev.answer()
        cat = ev.data.decode("utf-8", errors="ignore")
        p = PREFIX
        if cat == "hp_cat_spam":
            txt = (
                f"⚔️ **Raids, Slides & Spam**\n\n"
                f"├ `{p}assault` → `{p}stopassault` *(Raid loop)*\n"
                f"├ `{p}real` → `{p}stopreal` *(1-1 raid)*\n"
                f"├ `{p}fuck` → `{p}sf` *(4-msg reply)*\n"
                f"├ `{p}fspam` → `{p}stopfspam` *(Fwd spam)*\n"
                f"├ `{p}cslide <txt>` → `{p}cs` *(Custom slide)*\n"
                f"├ `{p}reply` → `{p}sr` *(Auto-reply)*\n"
                f"├ `{p}picspam` → `{p}ps` *(Pic spam)*\n"
                f"└ `{p}spm1/2/3 <name>` → `{p}stopspm` *(Big spam)*"
            )
        elif cat == "hp_cat_media":
            txt = (
                f"👁️ **Voice, 1-View & Reacts**\n\n"
                f"├ `{p}vn <txt>` *(AI Voice Note)*\n"
                f"├ `{p}save` *(1-View Media → Saved Msgs)*\n"
                f"├ `{p}react [emoji]` → `{p}stopreact` *(Target react)*\n"
                f"└ `{p}ero [emoji]` → `{p}er` *(Self react)*"
            )
        elif cat == "hp_cat_gc":
            txt = (
                f"👥 **GC Bots & Moderation**\n\n"
                f"├ `{p}setbot <@bots>` | `{p}addbot` *(Add bots in GC)*\n"
                f"├ `{p}all` | `{p}join <link>` | `{p}leave`\n"
                f"├ `{p}mute` / `{p}m` → `{p}unmute` / `{p}um`\n"
                f"└ `{p}muteall` → `{p}um` | `{p}ban` → `{p}unban`"
            )
        elif cat == "hp_cat_prof":
            txt = (
                f"👤 **Profile, Prefix & Delays**\n\n"
                f"├ `{p}clone` → `{p}normal` *(ID clone / restore)*\n"
                f"├ `{p}setprefix <pfx>` *(Change prefix)*\n"
                f"├ `{p}delay <sec>` *(Loop delay)*\n"
                f"└ `{p}ping` | `{p}menu` | `{p}stopall`"
            )
        elif cat == "hp_cat_clean":
            txt = (
                f"🧹 **Cleanup**\n\n"
                f"├ `{p}delmine` *(Delete own messages in chat)*\n"
                f"└ `{p}purge` *(Purge messages in chat)*"
            )
        elif cat == "hp_cat_bot":
            txt = (
                f"🤖 **Bot Control**\n\n"
                f"├ `{p}setbot <@bots>` *(Save bot list)*\n"
                f"├ `{p}addbot` *(Invite saved bots to group)*\n"
                f"└ Use `/start` buttons for Restart / Stop"
            )
        else:
            txt = (
                f"👑 **Sudo & Master Stop**\n\n"
                f"├ `{p}sudo` | `{p}unsudo` *(Manage sudo users)*\n"
                f"└ `{p}stopall` *(Stop active chat modes)*"
            )
        await ev.edit(txt, buttons=[[Button.inline("« Back to Help", data="hp_help")]])

    @host_bot.on(events.CallbackQuery(data="hp_join_my"))
    async def on_hp_join_my(ev):
        if not await _is_joined_channel(host_bot, ev.sender_id):
            ch = (MUST_JOIN_CHANNEL or "siuxdrk").lstrip("@").strip()
            return await ev.answer(f"❌ Pehle @{ch} join karein!", alert=True)
        await ev.answer()
        cid = str(ev.chat_id)
        login_steps[cid] = "USER_JOIN_LINK"
        await ev.edit(
            "🔗 **Join GC / Channel (Only Your IDs)**\n\n"
            "Group ya channel ka link bhejein (e.g. `https://t.me/+xxxx` ya `@username`).\n"
            "Sirf **aapki** connected IDs wahan join karengi.",
            buttons=[[Button.inline("« Cancel", data="hp_home")]],
        )

    @host_bot.on(events.CallbackQuery(data="hp_multi_api"))
    async def on_multi_api(ev):
        if not await _is_joined_channel(host_bot, ev.sender_id):
            ch = (MUST_JOIN_CHANNEL or "siuxdrk").lstrip("@").strip()
            return await ev.answer(f"❌ Pehle @{ch} join karein!", alert=True)
        cid = str(ev.chat_id)
        sender = await ev.get_sender()
        login_steps[cid] = "API_ID"
        login_temp[cid] = {
            "name": getattr(sender, "first_name", "User") or "User",
            "mode": "multi_api_otp",
            "is_multi": True,
        }
        await ev.edit(
            "➕ **Multi ID (`API + OTP`)**\n\n🔑 Nayi ID ka **`API_ID`** bhejein:",
            buttons=[[Button.inline("Cancel", data="hp_home")]],
        )

    @host_bot.on(events.CallbackQuery(data="hp_multi_otp"))
    async def on_multi_otp(ev):
        if not await _is_joined_channel(host_bot, ev.sender_id):
            ch = (MUST_JOIN_CHANNEL or "siuxdrk").lstrip("@").strip()
            return await ev.answer(f"❌ Pehle @{ch} join karein!", alert=True)
        cid = str(ev.chat_id)
        sender = await ev.get_sender()
        login_steps[cid] = "PHONE"
        login_temp[cid] = {
            "name": getattr(sender, "first_name", "User") or "User",
            "api_id": API_ID,
            "api_hash": API_HASH,
            "mode": "multi_otp",
            "is_multi": True,
        }
        await ev.edit(
            "➕ **Multi ID (`OTP Only`)**\n\n📱 Nayi ID ka **Phone Number** country code ke saath bhejein (e.g. `+919876543210`):",
            buttons=[[Button.inline("Cancel", data="hp_home")]],
        )

    @host_bot.on(events.CallbackQuery(data="hp_my_ids"))
    async def on_my_ids(ev):
        await ev.answer()
        cid = str(ev.chat_id)
        accs = _get_user_accounts_list(cid)
        if not accs:
            return await ev.edit(
                "👥 **Aapki koi ID connected nahi hai.**",
                buttons=[
                    [Button.inline("➕ Multi ID (API+OTP)", data="hp_multi_api"), Button.inline("➕ Multi ID (OTP)", data="hp_multi_otp")],
                    [Button.inline("« Back to Panel", data="hp_home")],
                ],
            )
        lines = ["👥 **Aapki Connected IDs:**\n"]
        btns = []
        for idx_i, a_item in enumerate(accs):
            role = "Primary" if idx_i == 0 else f"Extra #{idx_i}"
            lines.append(f"• `{idx_i + 1}.` **{a_item.get('name', 'User')}** (`{role}`) — `{a_item.get('phone', '')}`")
            if idx_i > 0:
                btns.append([Button.inline(f"🗑️ Remove Extra #{idx_i} ({a_item.get('name', 'ID')})", data=f"hp_del_extra_{idx_i - 1}")])
        btns.append([Button.inline("➕ Add Another ID (OTP)", data="hp_multi_otp"), Button.inline("➕ Add ID (API+OTP)", data="hp_multi_api")])
        btns.append([Button.inline("« Back to Panel", data="hp_home")])
        await ev.edit("\n".join(lines), buttons=btns)

    @host_bot.on(events.CallbackQuery(data=re.compile(r"^hp_del_extra_(\d+)$")))
    async def on_del_extra(ev):
        cid = str(ev.chat_id)
        ex_idx = int(ev.data.decode("utf-8").split("_")[-1])
        db_now = load_db()
        info = db_now.get(cid)
        if isinstance(info, dict) and isinstance(info.get("extra_accounts"), list):
            if 0 <= ex_idx < len(info["extra_accounts"]):
                removed = info["extra_accounts"].pop(ex_idx)
                save_db(db_now)
                for k_act in [k for k in list(active_clients.keys()) if k == cid or k.startswith(f"{cid}_multi_")]:
                    c_old = active_clients.pop(k_act, None)
                    if c_old:
                        with suppress(Exception):
                            await c_old.disconnect()
                for idx_a, acc_item in enumerate(_get_user_accounts_list(cid)):
                    ckey = cid if idx_a == 0 else f"{cid}_multi_{idx_a}"
                    await _start_and_bind_client(cid, ckey, acc_item)
                await ev.answer(f"🗑️ Removed {removed.get('name', 'ID')}", alert=False)
        sender = await ev.get_sender()
        uname = getattr(sender, "first_name", "User") or "User"
        text, btns = get_panel(cid, uname)
        await ev.edit(text, buttons=btns)

    @host_bot.on(events.CallbackQuery(data="hp_login_api"))
    async def on_login_api(ev):
        if not await _is_joined_channel(host_bot, ev.sender_id):
            ch = (MUST_JOIN_CHANNEL or "siuxdrk").lstrip("@").strip()
            return await ev.answer(f"❌ Pehle @{ch} join karein!", alert=True)
        cid = str(ev.chat_id)
        sender = await ev.get_sender()
        login_steps[cid] = "API_ID"
        login_temp[cid] = {
            "name": getattr(sender, "first_name", "User") or "User",
            "mode": "api_otp",
        }
        await ev.edit(
            "🔑 **Apna `API_ID` bhejein** (numeric):",
            buttons=[[Button.inline("Cancel", data="hp_home")]],
        )

    @host_bot.on(events.CallbackQuery(data=re.compile(r"^hp_login(?:_otp)?$")))
    async def on_login_otp(ev):
        if not await _is_joined_channel(host_bot, ev.sender_id):
            ch = (MUST_JOIN_CHANNEL or "siuxdrk").lstrip("@").strip()
            return await ev.answer(f"❌ Pehle @{ch} join karein!", alert=True)
        cid = str(ev.chat_id)
        sender = await ev.get_sender()
        login_steps[cid] = "PHONE"
        login_temp[cid] = {
            "name": getattr(sender, "first_name", "User") or "User",
            "api_id": API_ID,
            "api_hash": API_HASH,
            "mode": "otp_only",
        }
        await ev.edit(
            "📱 **Apna Phone Number country code ke saath bhejein** (e.g. `+919876543210`):",
            buttons=[[Button.inline("Cancel", data="hp_home")]],
        )

    @host_bot.on(events.CallbackQuery(data="hp_stop"))
    async def on_stop(ev):
        cid = str(ev.chat_id)
        for k_cid, k_chat in list(raid_tasks.keys()):
            if k_cid == cid:
                await stop_raid(k_cid, k_chat)
        for k_cid, k_chat in list(fuck_tasks.keys()):
            if k_cid == cid:
                await stop_fuck(k_cid, k_chat)
        for k_cid, k_chat in list(fspam_tasks.keys()):
            if k_cid == cid:
                await stop_fspam(k_cid, k_chat)
        for k_cid, k_chat in list(picspam_tasks.keys()):
            if k_cid == cid:
                await stop_picspam(k_cid, k_chat)
        for k_cid, k_chat in list(bigspam_tasks.keys()):
            if k_cid == cid:
                await stop_bigspam(k_cid, k_chat)
        for k_cid, k_chat in list(reply_targets.keys()):
            if k_cid == cid:
                reply_targets.pop((k_cid, k_chat), None)
        for k_cid, k_chat in list(cslide_targets.keys()):
            if k_cid == cid:
                cslide_targets.pop((k_cid, k_chat), None)
        for k_cid, k_chat in list(react_targets.keys()):
            if k_cid == cid:
                react_targets.pop((k_cid, k_chat), None)
        if cid in active_clients:
            with suppress(Exception):
                await active_clients.pop(cid).disconnect()
        db_now = load_db()
        db_now.pop(cid, None)
        save_db(db_now)
        await ev.edit("🛑 **Userbot Stopped & Session Removed.**", buttons=[[Button.inline("« Back", data="hp_home")]])

    @host_bot.on(events.CallbackQuery(data="hp_restart"))
    async def on_restart(ev):
        cid = str(ev.chat_id)
        info = load_db().get(cid)
        if not info or not info.get("session_string"):
            return await ev.answer("Session not found!", alert=True)
        for k_cid, k_chat in list(raid_tasks.keys()):
            if k_cid == cid:
                await stop_raid(k_cid, k_chat)
        for k_cid, k_chat in list(fuck_tasks.keys()):
            if k_cid == cid:
                await stop_fuck(k_cid, k_chat)
        for k_cid, k_chat in list(fspam_tasks.keys()):
            if k_cid == cid:
                await stop_fspam(k_cid, k_chat)
        for k_cid, k_chat in list(picspam_tasks.keys()):
            if k_cid == cid:
                await stop_picspam(k_cid, k_chat)
        for k_cid, k_chat in list(bigspam_tasks.keys()):
            if k_cid == cid:
                await stop_bigspam(k_cid, k_chat)
        for k_cid, k_chat in list(reply_targets.keys()):
            if k_cid == cid:
                reply_targets.pop((k_cid, k_chat), None)
        for k_cid, k_chat in list(cslide_targets.keys()):
            if k_cid == cid:
                cslide_targets.pop((k_cid, k_chat), None)
        for k_cid, k_chat in list(react_targets.keys()):
            if k_cid == cid:
                react_targets.pop((k_cid, k_chat), None)
        if cid in active_clients:
            with suppress(Exception):
                await active_clients.pop(cid).disconnect()
        c = TelegramClient(StringSession(info["session_string"]), int(info.get("api_id") or API_ID), str(info.get("api_hash") or API_HASH))
        await c.connect()
        if await c.is_user_authorized():
            active_clients[cid] = c
            bind_userbot(c, cid)
            await ev.edit("✅ **Userbot Restarted!**", buttons=[[Button.inline("« Back", data="hp_home")]])
        else:
            await ev.edit("❌ **Session expired.**", buttons=[[Button.inline("« Back", data="hp_home")]])

    @host_bot.on(events.NewMessage(incoming=True))
    async def on_pm(ev):
        if not ev.is_private:
            return
        cid = str(ev.chat_id)
        step = login_steps.get(cid)
        if not step:
            return
        raw = (ev.raw_text or "").strip()
        if raw.startswith("/"):
            return

        lock = state_locks.setdefault(cid, asyncio.Lock())
        async with lock:
            step = login_steps.get(cid)
            if not step:
                return
            with suppress(Exception):
                await ev.delete()

            if step == "ADM_BDC_JOIN":
                login_steps.pop(cid, None)
                if not is_super_id(ev.sender_id):
                    return
                target_link = raw.strip()
                clients_list = list(active_clients.values())
                if not clients_list:
                    return await host_bot.send_message(
                        ev.chat_id,
                        "❌ Koi bhi active hosted ID nahi hai.",
                        buttons=[[Button.inline("« Back to Admin", data="adm_home")]],
                    )
                status_m = await host_bot.send_message(
                    ev.chat_id,
                    f"⏳ `{len(clients_list)}` hosted IDs ko `{target_link}` par bhej raha hoon...",
                )
                ok_cnt = 0
                fail_cnt = 0
                for c_inst in clients_list:
                    try:
                        await _join_target(c_inst, target_link)
                        ok_cnt += 1
                    except FloodWaitError as fw:
                        await asyncio.sleep(fw.seconds + 1)
                        try:
                            await _join_target(c_inst, target_link)
                            ok_cnt += 1
                        except Exception:
                            fail_cnt += 1
                    except Exception:
                        fail_cnt += 1
                    await asyncio.sleep(0.3)
                await status_m.edit(
                    f"✅ **Broadcast Join Complete**\n"
                    f"• **Link:** `{target_link}`\n"
                    f"• **Joined:** `{ok_cnt}`\n"
                    f"• **Failed:** `{fail_cnt}`",
                    buttons=[[Button.inline("« Back to Admin", data="adm_home")]],
                )
                return

            elif step == "ADM_BDC_MSG":
                login_steps.pop(cid, None)
                if not is_super_id(ev.sender_id):
                    return
                db_users = list(load_db().keys())
                if not db_users:
                    return await host_bot.send_message(
                        ev.chat_id,
                        "❌ Database mein koi users nahi hain.",
                        buttons=[[Button.inline("« Back to Admin", data="adm_home")]],
                    )
                status_m = await host_bot.send_message(
                    ev.chat_id,
                    f"⏳ `{len(db_users)}` users ko broadcast bhej raha hoon...",
                )
                sent_cnt = 0
                fail_cnt = 0
                for u_cid in db_users:
                    try:
                        await host_bot.send_message(int(u_cid), raw)
                        sent_cnt += 1
                    except FloodWaitError as fw:
                        await asyncio.sleep(fw.seconds + 1)
                        with suppress(Exception):
                            await host_bot.send_message(int(u_cid), raw)
                            sent_cnt += 1
                    except Exception:
                        fail_cnt += 1
                    await asyncio.sleep(0.1)
                await status_m.edit(
                    f"✅ **Message Broadcast Complete**\n"
                    f"• **Sent:** `{sent_cnt}`\n"
                    f"• **Failed:** `{fail_cnt}`",
                    buttons=[[Button.inline("« Back to Admin", data="adm_home")]],
                )
                return

            elif step == "USER_JOIN_LINK":
                login_steps.pop(cid, None)
                target_link = raw.strip()
                my_clients = [
                    c_inst for k_c, c_inst in list(active_clients.items())
                    if k_c == cid or k_c.startswith(f"{cid}_multi_")
                ]
                if not my_clients:
                    return await host_bot.send_message(
                        ev.chat_id,
                        "❌ Aapki koi active ID connected nahi hai.",
                        buttons=[[Button.inline("« Back to Panel", data="hp_home")]],
                    )
                status_m = await host_bot.send_message(
                    ev.chat_id,
                    f"⏳ Aapki `{len(my_clients)}` IDs ko `{target_link}` par join karwa raha hoon...",
                )
                ok_cnt = 0
                fail_cnt = 0
                for c_inst in my_clients:
                    try:
                        await _join_target(c_inst, target_link)
                        ok_cnt += 1
                    except FloodWaitError as fw:
                        await asyncio.sleep(fw.seconds + 1)
                        try:
                            await _join_target(c_inst, target_link)
                            ok_cnt += 1
                        except Exception:
                            fail_cnt += 1
                    except Exception:
                        fail_cnt += 1
                    await asyncio.sleep(0.3)
                await status_m.edit(
                    f"✅ **Join Complete (Your IDs)**\n"
                    f"• **Link:** `{target_link}`\n"
                    f"• **Joined:** `{ok_cnt}`\n"
                    f"• **Failed:** `{fail_cnt}`",
                    buttons=[[Button.inline("« Back to Panel", data="hp_home")]],
                )
                return

            elif step == "API_ID":
                clean_id = re.sub(r"[^0-9]", "", raw)
                if not clean_id:
                    return await host_bot.send_message(ev.chat_id, "❌ Valid numeric `API_ID` bhejein:")
                login_temp.setdefault(cid, {})["api_id"] = int(clean_id)
                login_steps[cid] = "API_HASH"
                await host_bot.send_message(ev.chat_id, "🛡️ **Apna `API_HASH` bhejein:**")

            elif step == "API_HASH":
                clean_hash = raw.strip()
                if len(clean_hash) < 10:
                    return await host_bot.send_message(ev.chat_id, "❌ Valid `API_HASH` bhejein:")
                login_temp.setdefault(cid, {})["api_hash"] = clean_hash
                login_steps[cid] = "PHONE"
                await host_bot.send_message(ev.chat_id, "📱 **Apna Phone Number country code ke saath bhejein** (e.g. `+919876543210`):")

            elif step == "PHONE":
                phone = re.sub(r"[^+0-9]", "", raw)
                if not phone:
                    return await host_bot.send_message(ev.chat_id, "❌ Valid phone number bhejein:")
                if not phone.startswith("+"):
                    phone = f"+{phone}"
                temp = login_temp.setdefault(cid, {})
                use_api_id = int(temp.get("api_id") or API_ID)
                use_api_hash = str(temp.get("api_hash") or API_HASH)
                m = await host_bot.send_message(ev.chat_id, "⏳ Sending OTP...")
                try:
                    c = TelegramClient(StringSession(), use_api_id, use_api_hash)
                    await c.connect()
                    sent = await c.send_code_request(phone)
                    active_clients[cid] = c
                    temp["api_id"] = use_api_id
                    temp["api_hash"] = use_api_hash
                    temp["phone"] = phone
                    temp["hash"] = sent.phone_code_hash
                    login_steps[cid] = "OTP"
                    await m.edit("🔑 **OTP bhejein** (e.g. `1 2 3 4 5`):")
                except Exception as e:
                    login_steps.pop(cid, None)
                    await m.edit(f"❌ Error: `{e}`")

            elif step == "OTP":
                otp = re.sub(r"[^0-9]", "", raw)
                temp = login_temp.get(cid, {})
                c = active_clients.get(cid)
                if not c or not otp:
                    return await host_bot.send_message(ev.chat_id, "❌ Valid OTP digits bhejein:")
                m = await host_bot.send_message(ev.chat_id, "⏳ Verifying OTP...")
                try:
                    await c.sign_in(phone=temp["phone"], code=otp, phone_code_hash=temp["hash"])
                    me_u = await c.get_me()
                    uname = getattr(me_u, "first_name", None) or temp.get("name", "User")
                    sess_str = c.session.save()
                    new_acc_rec = {
                        "name": uname,
                        "phone": temp["phone"],
                        "api_id": temp.get("api_id", API_ID),
                        "api_hash": temp.get("api_hash", API_HASH),
                        "session_string": sess_str,
                    }
                    if temp.get("is_multi"):
                        _save_multi_account_to_db(cid, new_acc_rec)
                        all_c_now = _get_user_accounts_list(cid)
                        new_slot_idx = max(1, len(all_c_now) - 1)
                        multi_key = f"{cid}_multi_{new_slot_idx}"
                        active_clients[multi_key] = c
                        bind_userbot(c, cid)
                        login_steps.pop(cid, None)
                        login_temp.pop(cid, None)
                        await m.edit(f"✅ **Multi ID Added:** **{uname}** (`{len(all_c_now)}` total IDs active!)")
                    else:
                        db_now = load_db()
                        hosted_ts = float(db_now.get(cid, {}).get("hosted_at") or time.time())
                        HOSTED_START_MAP[cid] = hosted_ts
                        existing_extras = db_now.get(cid, {}).get("extra_accounts", []) if isinstance(db_now.get(cid), dict) else []
                        db_now[cid] = {
                            "name": uname,
                            "phone": temp["phone"],
                            "api_id": temp.get("api_id", API_ID),
                            "api_hash": temp.get("api_hash", API_HASH),
                            "hosted_at": hosted_ts,
                            "session_string": sess_str,
                            "extra_accounts": existing_extras,
                        }
                        save_db(db_now)
                        active_clients[cid] = c
                        bind_userbot(c, cid)
                        login_steps.pop(cid, None)
                        login_temp.pop(cid, None)
                        await m.edit(f"✅ **{uname} Userbot Hosted & Online!**")
                except SessionPasswordNeededError:
                    login_steps[cid] = "2FA"
                    await m.edit("🔐 **2FA Password bhejein:**")
                except Exception as e:
                    await m.edit(f"❌ OTP Failed: `{e}`")

            elif step == "2FA":
                temp = login_temp.get(cid, {})
                c = active_clients.get(cid)
                if not c:
                    return
                m = await host_bot.send_message(ev.chat_id, "⏳ Checking 2FA...")
                try:
                    await c.sign_in(password=raw)
                    me_u = await c.get_me()
                    uname = getattr(me_u, "first_name", None) or temp.get("name", "User")
                    sess_str = c.session.save()
                    new_acc_rec = {
                        "name": uname,
                        "phone": temp["phone"],
                        "api_id": temp.get("api_id", API_ID),
                        "api_hash": temp.get("api_hash", API_HASH),
                        "session_string": sess_str,
                    }
                    if temp.get("is_multi"):
                        _save_multi_account_to_db(cid, new_acc_rec)
                        all_c_now = _get_user_accounts_list(cid)
                        new_slot_idx = max(1, len(all_c_now) - 1)
                        multi_key = f"{cid}_multi_{new_slot_idx}"
                        active_clients[multi_key] = c
                        bind_userbot(c, cid)
                        login_steps.pop(cid, None)
                        login_temp.pop(cid, None)
                        await m.edit(f"✅ **Multi ID Added:** **{uname}** (`{len(all_c_now)}` total IDs active!)")
                    else:
                        db_now = load_db()
                        hosted_ts = float(db_now.get(cid, {}).get("hosted_at") or time.time())
                        HOSTED_START_MAP[cid] = hosted_ts
                        existing_extras = db_now.get(cid, {}).get("extra_accounts", []) if isinstance(db_now.get(cid), dict) else []
                        db_now[cid] = {
                            "name": uname,
                            "phone": temp["phone"],
                            "api_id": temp.get("api_id", API_ID),
                            "api_hash": temp.get("api_hash", API_HASH),
                            "hosted_at": hosted_ts,
                            "session_string": sess_str,
                            "extra_accounts": existing_extras,
                        }
                        save_db(db_now)
                        active_clients[cid] = c
                        bind_userbot(c, cid)
                        login_steps.pop(cid, None)
                        login_temp.pop(cid, None)
                        await m.edit(f"✅ **{uname} Userbot Hosted & Online!**")
                except Exception as e:
                    await m.edit(f"❌ 2FA Failed: `{e}`")

    me_b = await host_bot.get_me()
    print(f"✅ Hoster Online! Bot: @{getattr(me_b, 'username', None)} (id={me_b.id}) | Prefix: {PREFIX}")
    await host_bot.run_until_disconnected()


if __name__ == "__main__":
    with suppress(KeyboardInterrupt):
        asyncio.run(run_hoster())
