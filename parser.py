from dataclasses import dataclass
import random
import re
from typing import List, Optional, Tuple
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from config import STYLE_MAP, VALID_BUTTON_STYLES

AUTO_STYLES = list(VALID_BUTTON_STYLES)


@dataclass
class Btn:
    text: str
    url: Optional[str] = None
    callback_data: Optional[str] = None
    popup_text: Optional[str] = None
    style: Optional[str] = None


def random_style() -> str:
    return random.choice(AUTO_STYLES)


def extract_emojis(raw_text: str) -> List[str]:
    if not raw_text:
        return []
    tokens = re.findall(
        r"[\U0001F300-\U0001FAFF\u2600-\u27BF\uFE0F\u200D]+",
        raw_text,
    )
    cleaned: List[str] = []
    for tok in tokens:
        t = tok.strip()
        if t and t not in cleaned:
            cleaned.append(t)
    return cleaned


def parse_reaction_rows(raw_text: str) -> Tuple[List[List[str]], List[str]]:
    """
    Supports:
      💗 / 💗
      🥵 / 😅 / 💗
    Returns (rows_of_emojis, flat_unique_emojis)
    """
    rows: List[List[str]] = []
    flat: List[str] = []
    for line in (raw_text or "").splitlines():
        line = line.strip()
        if not line:
            continue
        parts = re.split(r"\s*(?:/|\|\||&&)\s*", line)
        row_emojis: List[str] = []
        for p in parts:
            found = extract_emojis(p)
            if found:
                row_emojis.extend(found)
        if not row_emojis:
            row_emojis = extract_emojis(line)
        if row_emojis:
            rows.append(row_emojis)
            for e in row_emojis:
                if e not in flat:
                    flat.append(e)
    return rows, flat


def make_button(btn: Btn) -> InlineKeyboardButton:
    kwargs = {}
    if btn.url:
        kwargs["url"] = btn.url
    elif btn.callback_data:
        kwargs["callback_data"] = btn.callback_data

    raw_style = (btn.style or random_style()).strip().lower()
    mapped_style = STYLE_MAP.get(raw_style, raw_style)
    if mapped_style in VALID_BUTTON_STYLES:
        kwargs["api_kwargs"] = {"style": mapped_style}

    try:
        return InlineKeyboardButton(btn.text, **kwargs)
    except TypeError:
        kwargs.pop("api_kwargs", None)
        return InlineKeyboardButton(btn.text, **kwargs)


def parse_buttons(raw_text: str) -> List[List[dict]]:
    rows: List[List[dict]] = []
    for idx, line in enumerate(raw_text.strip().splitlines()):
        line = line.strip()
        if not line:
            continue
        parts = re.split(r"\s*(?:&&|\|)\s*", line)
        row_items: List[dict] = []
        for p_idx, part in enumerate(parts):
            part = part.strip()
            if not part:
                continue

            clean = re.sub(
                r"(?:\s*-\s*|\s*\[)(?:red|blue|green|pink|danger|primary|success)\]?\s*$",
                "",
                part,
                flags=re.I,
            ).strip()

            style = random_style()

            if " - " in clean:
                label, target = [x.strip() for x in clean.split(" - ", 1)]
                if target.lower().startswith("popup:"):
                    popup = target.split(":", 1)[1].strip()
                    row_items.append({
                        "text": label,
                        "popup": popup,
                        "cb": f"pop:{idx}:{p_idx}",
                        "style": style,
                    })
                else:
                    row_items.append({
                        "text": label,
                        "url": target,
                        "style": style,
                    })
            else:
                emojis = extract_emojis(clean)
                label = " ".join(emojis) if emojis else clean
                row_items.append({
                    "text": label,
                    "popup": f"Reaction: {label}",
                    "cb": f"pop:{idx}:{p_idx}",
                    "style": style,
                })

        if row_items:
            rows.append(row_items)
    return rows


def rows_to_markup(rows: List[List[dict]]) -> Optional[InlineKeyboardMarkup]:
    if not rows:
        return None
    kb = []
    for row in rows:
        kb_row = []
        for item in row:
            kb_row.append(
                make_button(
                    Btn(
                        text=item["text"],
                        url=item.get("url"),
                        callback_data=item.get("cb"),
                        popup_text=item.get("popup"),
                        style=item.get("style") or random_style(),
                    )
                )
            )
        kb.append(kb_row)
    return InlineKeyboardMarkup(kb)hhj


def parse_post_link(link: str) -> Tuple[Optional[object], Optional[int]]:
    link = (link or "").strip()
    m_priv = re.search(r"t\.me/c/(\d+)/(\d+)", link)
    if m_priv:
        return int(f"-100{m_priv.group(1)}"), int(m_priv.group(2))
    m_pub = re.search(r"t\.me/([A-Za-z0-9_]+)/(\d+)", link)
    if m_pub:
        return f"@{m_pub.group(1)}", int(m_pub.group(2))
    return None, None
