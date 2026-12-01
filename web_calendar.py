"""Import the full GCatholic calendar for browsing, separately from the ICS feed."""

import argparse
import json
import re
from datetime import date, timedelta
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import urlopen

SOURCE_URL = "https://gcatholic.org/calendar/2027/VN-D-vi"
WEB_DATA_FILE = "web_calendar_2027.json"
RANKS = {"T": "Lễ trọng", "K": "Lễ kính", "N": "Lễ nhớ",
         "n": "Lễ nhớ tùy ý", "n*": "Lễ nhớ tùy ý*"}
COLORS = {"feastw": "(Tr)", "feastr": "(Đ)", "feastg": "(X)",
          "feastv": "(Tm)", "feastp": "(H)", "feastb": "(Đen)"}
WEEKDAYS = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật"]
ORDINARY_DAY_TITLE = re.compile(
    r"^(?:Thứ (?:Hai|Ba|Tư|Năm|Sáu|Bảy) (?:trong tuần|sau)\b"
    r"|\d{1,2} tháng 12 Mùa Vọng\b|Ngày thứ \S+ trong tuần Bát Nhật\b)",
    re.IGNORECASE,
)


def is_ordinary_celebration(celebration):
    # Preserve ranked celebrations, Sundays, Ash Wednesday and the Paschal Triduum.
    return not celebration["rank_code"] and bool(ORDINARY_DAY_TITLE.match(celebration["title"]))


class GCatholicParser(HTMLParser):
    """Read date IDs and celebration rows, including rows sharing the same date."""

    def __init__(self, year):
        super().__init__()
        self.year = year
        self.days = []
        self.day = None
        self.season = ""
        self.season_text = None
        self.celebration = None
        self.title_text = None
        self.in_row = False
        self.rank_text = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = attrs.get("class", "").split()
        if tag == "tr":
            self.in_row = True
            self.celebration = {"title": "", "rank_code": "", "colors": []}
            self.title_text = None
            row_id = attrs.get("id", "")
            if re.fullmatch(r"\d{4}", row_id):
                day = date(self.year, int(row_id[:2]), int(row_id[2:]))
                self.day = {"date": day.isoformat(), "season": self.season, "celebrations": []}
                self.days.append(self.day)
        if tag == "div" and "season" in classes:
            self.season_text = []
        if not self.in_row:
            return
        if tag == "a" and attrs.get("title", "").startswith("Lễ "):
            self.rank_text = []
        if tag == "p" and "indent" in classes:
            self.title_text = []
        if self.title_text is not None:
            for class_name in classes:
                color = COLORS.get(class_name)
                if color and color not in self.celebration["colors"]:
                    self.celebration["colors"].append(color)

    def handle_data(self, data):
        if self.season_text is not None:
            self.season_text.append(data)
        if self.rank_text is not None:
            self.rank_text.append(data)
        if self.title_text is not None:
            self.title_text.append(data)

    def handle_endtag(self, tag):
        if tag == "div" and self.season_text is not None:
            self.season = " ".join("".join(self.season_text).split())
            self.season_text = None
        if tag == "a" and self.rank_text is not None:
            code = "".join(self.rank_text).strip()
            if code not in RANKS:
                raise ValueError(f"Unknown celebration rank: {code}")
            self.celebration["rank_code"] = code
            self.rank_text = None
        if tag == "p" and self.title_text is not None:
            self.celebration["title"] = " ".join("".join(self.title_text).split())
            self.title_text = None
        if tag == "tr":
            if self.day and self.celebration and self.celebration["title"]:
                self.day["celebrations"].append(self.celebration)
            self.celebration = None
            self.in_row = False


def import_calendar(html, year=2027):
    parser = GCatholicParser(year)
    parser.feed(html)
    expected = []
    current = date(year, 1, 1)
    while current.year == year:
        expected.append(current.isoformat())
        current += timedelta(days=1)
    if [day["date"] for day in parser.days] != expected:
        raise ValueError("Source must contain every date of the year exactly once, in order")
    if not all(day["celebrations"] and day["season"] for day in parser.days):
        raise ValueError("Missing celebrations or seasons in source calendar")
    return {"year": year, "source_url": SOURCE_URL, "days": parser.days}


def load_web_events(path, subscription_events):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    selected = {event["date"] for event in subscription_events}
    events = []
    for day in data["days"]:
        event_date = date.fromisoformat(day["date"])
        celebrations = [dict(item, rank=RANKS.get(item["rank_code"], ""),
                             is_ordinary=is_ordinary_celebration(item))
                        for item in day["celebrations"]]
        primary = celebrations[0]
        is_solemnity = primary["rank_code"] == "T" or event_date in selected
        rank = "LỄ TRỌNG" if is_solemnity else primary["rank"] or None
        details = [day["season"]]
        details.extend(f"{item['rank'] or 'Ngày phụng vụ'}: {item['title']}"
                       for item in celebrations)
        events.append({
            "date": event_date,
            "date_str": f"{event_date.day}/{event_date.month}/{event_date.year}",
            "day_of_week": WEEKDAYS[event_date.weekday()],
            "summary": primary["title"],
            "clean_title": primary["title"],
            "description": "\n".join(details),
            "rank": rank,
            "colors": primary["colors"],
            "readings": [],
            "notes": [],
            "season": day["season"],
            "celebrations": celebrations,
            "source_url": f"{data['source_url']}#{event_date:%m%d}",
            "is_solemnity": is_solemnity,
            "is_feast": primary["rank_code"] == "K",
            "is_sunday": event_date.weekday() == 6,
            "in_subscription": event_date in selected,
            "needs_alarm": False,
        })
    return events


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-html", type=Path, help="Read a saved source page instead of downloading")
    parser.add_argument("--output", type=Path, default=Path(WEB_DATA_FILE))
    args = parser.parse_args()
    if args.input_html:
        html = args.input_html.read_text(encoding="utf-8")
    else:
        with urlopen(SOURCE_URL, timeout=30) as response:
            html = response.read().decode("utf-8")
    data = import_calendar(html)
    args.output.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Imported {len(data['days'])} days to {args.output}")


if __name__ == "__main__":
    main()
