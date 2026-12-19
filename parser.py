from dataclasses import dataclass
import re
from typing import List, Optional
from telegram import InlineKeyboardButton
from config import STYLE_MAP, VALID_BUTTON_STYLES


@dataclass
class Btn:
    text: str
    url: Optional[str] = None
    callback_data: Optional[str] = None
    style: Optional[str] = None  # danger (Red) | primary (Blue) | success (Green)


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


def parse_buttons(raw_text: str) -> List[List[Btn]]:
    rows: List[List[Btn]] = []
    for line in raw_text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        parts = re.split(r"\s*(?:&&|\|)\s*", line)
        row: List[Btn] = []
        for part in parts:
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
            label, url = [x.strip() for x in clean.split(" - ", 1)]
            row.append(Btn(text=label, url=url, style=style))
        if row:
            rows.append(row)
    return rows
