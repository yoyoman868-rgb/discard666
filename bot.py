# bot.py
# Discord 中↔英 即時互譯 Bot（免 DeepL / 免任何翻譯 API Key）
# - 只需要 DISCORD_BOT_TOKEN
# - 使用 googletrans（免費，非官方）
# 指令：!tr on / !tr off / !tr status / !tr langs zh en

import os, re, json
from typing import Optional
import discord
from discord.ext import commands
from googletrans import Translator

TOKEN = os.getenv("DISCORD_BOT_TOKEN", "").strip()
if not TOKEN:
    raise SystemExit("請先設定環境變數 DISCORD_BOT_TOKEN")

INTENTS = discord.Intents.default()
INTENTS.message_content = True
bot = commands.Bot(command_prefix="!", intents=INTENTS, help_command=None)

translator = Translator()

CONFIG_PATH = "config.json"
DEFAULT_LANGS = ("zh", "en")
CJK_RE = re.compile(r"[\u4e00-\u9fff]")

def contains_cjk(s: str) -> bool:
    return bool(CJK_RE.search(s))

def load_cfg():
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

def save_cfg(cfg):
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)

CFG = load_cfg()

def get_channel_cfg(cid: int):
    k = str(cid)
    if k not in CFG:
        CFG[k] = {"enabled": False, "langs": list(DEFAULT_LANGS)}
        save_cfg(CFG)
    return CFG[k]

@bot.event
async def on_ready():
    print(f"登入 {bot.user}")

@bot.command(name="tr")
async def tr(ctx: commands.Context, sub: Optional[str]=None, a: Optional[str]=None, b: Optional[str]=None):
    ch = ctx.channel
    if not sub:
        await ctx.reply("用法：`!tr on` / `!tr off` / `!tr status` / `!tr langs zh en`")
        return
    sub = sub.lower()
    if sub == "on":
        CFG[str(ch.id)] = {"enabled": True, "langs": list(DEFAULT_LANGS)}
        save_cfg(CFG)
        await ctx.reply("✅ 本頻道已啟用 **中文↔英文** 即時翻譯。")
    elif sub == "off":
        get_channel_cfg(ch.id)["enabled"] = False
        save_cfg(CFG)
        await ctx.reply("⏸️ 已停用翻譯。")
    elif sub == "status":
        c = get_channel_cfg(ch.id)
        await ctx.reply(f"ℹ️ enabled={c.get('enabled', False)}，langs={tuple(c.get('langs', DEFAULT_LANGS))}")
    elif sub == "langs":
        if not (a and b) or set([a,b]) != {"zh","en"}:
            await ctx.reply("目前只支援 `zh en` 雙向。例：`!tr langs zh en`")
            return
        c = get_channel_cfg(ch.id)
        c["langs"] = [a,b]
        save_cfg(CFG)
        await ctx.reply(f"✅ 已設定雙語為 `{a} ↔ {b}`")
    else:
        await ctx.reply("未知子指令。")

@bot.event
async def on_message(message: discord.Message):
    if message.author.bot:
        return
    await bot.process_commands(message)
    c = get_channel_cfg(message.channel.id)
    if not c.get("enabled", False):
        return
    if message.content.strip().startswith("!tr"):
        return

    text = message.content.strip()
    if not text:
        return

    is_cjk = contains_cjk(text)
    target = "en" if is_cjk else "zh-TW"
    header = "🇨🇳→🇺🇸" if is_cjk else "🇺🇸→🇨🇳"
    try:
        res = translator.translate(text, dest=target)
        out = res.text.strip()
        if out and out != text:
            await message.reply(f"{header} **翻譯：** {out}", mention_author=False)
    except Exception as e:
        print("翻譯錯誤：", e)

if __name__ == "__main__":
    bot.run(TOKEN)
