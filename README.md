# ✨ Nova Forward Bot (`@NovaForwdbot`)

<p align="center">
  <img src="https://files.catbox.moe/473kng.png" alt="Nova Forward Bot Start Screen" width="420" />
</p>

<p align="center">
  <a href="https://t.me/CoderNova"><img src="https://img.shields.io/badge/Owner-%40CoderNova-crimson?style=for-the-badge&logo=telegram" alt="Owner" /></a>
  <a href="https://t.me/NovaBot_Update"><img src="https://img.shields.io/badge/Update-%40NovaBot__Update-blue?style=for-the-badge&logo=telegram" alt="Update" /></a>
  <a href="https://t.me/+C7gu3hgdX3ljNTZh"><img src="https://img.shields.io/badge/Support-Telegram%20Group-success?style=for-the-badge&logo=telegram" alt="Support" /></a>
</p>

> **ɴᴏᴠᴀ ᴄʜᴀɴɴᴇʟ ʜᴇʟᴘ & ꜰᴡᴅ ʙᴏᴛ** — Channel-only modular Telegram posting, auto-reaction, post editing, and deployment bot built with `python-telegram-bot`, `aiohttp`, and optional MongoDB Atlas persistence.

---

## 📌 Key Features

- **Channel-Only Admin Detection**: Automatically tracks channels where the bot is admin via `MY_CHAT_MEMBER` and syncs on startup while excluding log groups.
- **Smart Force-Subscribe (FSub)**: Checks each channel individually and only displays join buttons for channels the user has not joined yet.
- **Create & Confirm Flow**: Notification toggle, photo/caption or caption-only drafts, unlimited inline/emoji buttons with automatic random styles, pin option, draft saving, channel picker (without exposing channel IDs in menus), and confirmation screen.
- **Custom Auto-Reactions & Builder**: Supports `/setreact` and post-level reaction input (`💗 / 💗`, `🥵 / 😅 / 💗`, multi-line) applied to both channel reactions and inline reaction rows.
- **Edit All Post via Link**: Edit buttons, media + caption, or caption-only on existing posts using `t.me/c/...` or `t.me/...` links.
- **Back Navigation & Owner Stats**: `⬅️ ʙᴀᴄᴋ` buttons across steps and `/stat` (or `/stats`) for owner counts.
- **Render Health Server**: Runs an `aiohttp` health endpoint (`/` and `/health`) for keep-alive cron jobs alongside optional MongoDB persistence.

---

## 🗂️ Repository Structure

```text
nova-fwd-bot/
├── config.py
├── parser.py
├── keyboards.py
├── handlers.py
├── server.py
├── main.py
├── requirements.txt
└── render.yaml
