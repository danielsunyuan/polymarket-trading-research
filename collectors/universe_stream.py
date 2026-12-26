from __future__ import annotations
import re
from datetime import datetime


WEATHER_LINE_SLUG_RE = re.compile(
    r"(?:highest|lowest)-temperature-in-london-on-.+-(\d+(?:\.\d+)?)c(?:orbelow|orhigher)?$",
    re.IGNORECASE,
)


WEATHER_DATE_SLUG_RE = re.compile(
    r"(?:highest|lowest)-temperature-in-london-on-([a-z]+)-(\d{1,2})-(\d{4})",
    re.IGNORECASE,
)


WEATHER_LINE_QUESTION_RE = re.compile(r"\b(\d+(?:\.\d+)?)\s*°?\s*c\b", re.IGNORECASE)


def _extract_weather_line_c(slug: str, question: str) -> float | None:
    slug_match = WEATHER_LINE_SLUG_RE.search((slug or "").lower())
    if slug_match:
        return float(slug_match.group(1))
    question_match = WEATHER_LINE_QUESTION_RE.search(question or "")
    if question_match:
        return float(question_match.group(1))
    return None


def _extract_london_weather_target_date(slug: str) -> str | None:
    match = WEATHER_DATE_SLUG_RE.search((slug or "").lower())
    if not match:
        return None
    month_name, day, year = match.groups()
    try:
        parsed = datetime.strptime(f"{month_name} {day} {year}", "%B %d %Y")
    except ValueError:
        return None
    return parsed.date().isoformat()


def _parse_book_levels(raw: dict, side: str, max_levels: int = 20) -> list[list]:
    """Parse bid/ask levels from WS book event."""
    levels = []
    for entry in raw.get(side, []):
        try:
            levels.append([float(entry["price"]), float(entry["size"])])
        except (KeyError, ValueError, TypeError):
            continue
    if side == "bids":
        return levels[-max_levels:]  # bids ascending, take last N
    return levels[:max_levels]  # asks ascending, take first N
