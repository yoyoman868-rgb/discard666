# Discord 中↔英 即時互譯 Bot（免 DeepL）

## 只需要
- `DISCORD_BOT_TOKEN`（必填）

## 快速啟動
```bash
pip install -r requirements.txt
# Windows
set DISCORD_BOT_TOKEN=你的Token && python bot.py
# macOS/Linux
DISCORD_BOT_TOKEN=你的Token python bot.py
```
到要翻譯的頻道輸入 `!tr on` 即可開始。

## 權限
- 在 Discord 開發者後台啟用 **MESSAGE CONTENT INTENT**
- 邀請 Bot 時給：View Channels / Send Messages / Read Message History
