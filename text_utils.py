import os
from typing import List, Tuple

def truncate_text(text: str, max_chars_env: str, default_max: int) -> Tuple[str, bool]:
    try:
        max_chars = int(os.getenv(max_chars_env, str(default_max)))
    except Exception:
        max_chars = default_max
    if text is None:
        return "", False
    if len(text) <= max_chars:
        return text, False
    return text[:max_chars] + "\n\n...[truncated]...", True

def truncate_list(items: List[str], max_items_env: str, default_max: int) -> Tuple[List[str], bool]:
    try:
        max_items = int(os.getenv(max_items_env, str(default_max)))
    except Exception:
        max_items = default_max
    if len(items) <= max_items:
        return items, False
    return items[:max_items], True


