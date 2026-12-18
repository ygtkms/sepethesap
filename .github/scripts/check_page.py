"""Checks for the privacy policy page that HTML validators don't cover.

- The page has a meta description, so the Play Store link and search results
  show a short summary.
- The Turkish "Son güncelleme" date and the English "Last updated" date are the
  same day. It's easy to change one and forget the other.
"""
import re
import sys
from datetime import date
from pathlib import Path

TR_MONTHS = ["ocak", "şubat", "mart", "nisan", "mayıs", "haziran", "temmuz",
             "ağustos", "eylül", "ekim", "kasım", "aralık"]
EN_MONTHS = ["january", "february", "march", "april", "may", "june", "july",
             "august", "september", "october", "november", "december"]


def parse(text: str, months: list[str]) -> date:
    day, month, year = text.split()
    return date(int(year), months.index(month.lower()) + 1, int(day))


def main(path: str) -> int:
    html = Path(path).read_text(encoding="utf-8")
    errors = []

    if not re.search(r'<meta\s+name="description"\s+content="[^"]{50,200}"', html):
        errors.append("missing meta description (50-200 characters)")

    tr = re.search(r"Son güncelleme:\s*([^<]+)<", html)
    en = re.search(r"Last updated:\s*([^<]+)<", html)
    if not tr or not en:
        errors.append("could not find both 'Son güncelleme' and 'Last updated' dates")
    else:
        try:
            tr_date = parse(tr.group(1).strip(), TR_MONTHS)
            en_date = parse(en.group(1).strip(), EN_MONTHS)
        except ValueError as exc:
            errors.append(f"cannot read update date: {exc}")
        else:
            if tr_date != en_date:
                errors.append(f"update dates differ: Turkish {tr_date}, English {en_date}")
            elif tr_date > date.today():
                errors.append(f"update date {tr_date} is in the future")

    for e in errors:
        print(f"{path}: {e}")
    if not errors:
        print(f"{path}: ok")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "index.html"))
