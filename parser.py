from dataclasses import dataclass
import re
from typing import List, Optional
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from config import STYLE_MAP, VALID_BUTTON_STYLES


@dataclass
class Btn:
    text: str
    url: Optional[str] = None
    callback_data: Optional[str] = None
    popup_text: Optional[str] = None
    style: Optional[str] = None


def make_button(btn: Btn) -> InlineKeyboardButton:
    kwargs = {}
    if btn.url:
        kwargs["url"] = btn.url
    elif btn.callback_data:
        kwargs["callback_data"] = btn.callback_data

    raw_style = (btn.style or "").strip().lower()
    mapped_style = STYLE_MAP.get(raw_style, raw_style)
    if mapped_style in VALID_BUTTON_STYLES:
        kwargs["api_kwargs"] = {"style": mapped_style}

    try:
        return InlineKeyboardButton(btn.text, **kwargs)
    except TypeError:
        kwargs.pop("api_kwargs", None)
        return InlineKeyboardButton(btn.text, **kwargs)


def parse_buttons(raw_text: str) -> List[List[dict]]:
    """
    Supports:
    - Label - https://t.me/link [red|blue|green]
    - Label - popup: Alert text
    - Multiple in one row using && or |
    """
    rows: List[List[dict]] = []
    for idx, line in enumerate(raw_text.strip().splitlines()):
        line = line.strip()
        if not line:
            continue
        parts = re.split(r"\s*(?:&&|\|)\s*", line)
        row_items = []
        for p_idx, part in enumerate(parts):
            m = re.search(
                r"\[(red|blue|green|pink|danger|primary|success)\]\s*$",
                part,
                re.I,
            )
            style = STYLE_MAP[m.group(1).lower()] if m else None
            clean = re.sub(
                r"\[(red|blue|green|pink|danger|primary|success)\]\s*$",
                "",
                part,
                flags=re.I,
            ).strip()
            if " - " not in clean:
                continue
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
                        style=item.get("style"),
                    )
                )
            )
        kb.append(kb_row)
    return InlineKeyboardMarkup(kb)
