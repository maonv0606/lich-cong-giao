"""A separate, repeatable notification test; never writes the main calendar."""

from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from generate_calendar import escape_ics_text, fold_ics_line

VIETNAM = ZoneInfo("Asia/Ho_Chi_Minh")


def build_test_calendar(start_timestamp):
    started = datetime.fromtimestamp(start_timestamp, timezone.utc)
    alarms = [started + timedelta(minutes=minutes) for minutes in (5, 10)]
    # Keep both alerts within or before the event's all-day date at midnight boundaries.
    event_day = alarms[-1].astimezone(VIETNAM).date()
    midnight = datetime.combine(event_day, datetime.min.time(), VIETNAM)
    stamp = started.strftime("%Y%m%dT%H%M%SZ")
    times = [alarm.astimezone(VIETNAM).strftime("%H:%M:%S %d/%m/%Y") for alarm in alarms]
    description = (
        f"Thông báo 1: {times[0]}. Thông báo 2: {times[1]}. "
        "Giờ Việt Nam. Bật ngày giờ tự động, múi giờ Việt Nam và Cảnh báo sự kiện. "
        "Hủy đăng ký riêng lịch thử sau khi kiểm tra."
    )
    lines = [
        "BEGIN:VCALENDAR", "VERSION:2.0",
        "PRODID:-//Catholic Calendar Vietnam//EN", "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
        "X-WR-CALNAME:THỬ - Lịch Phụng Vụ (2 thông báo)",
        f"X-WR-CALDESC:{escape_ics_text(description)}",
        "X-WR-TIMEZONE:Asia/Ho_Chi_Minh",
        "BEGIN:VEVENT", f"UID:catholic-test-{start_timestamp}@phungvu.vn",
        f"DTSTAMP:{stamp}", f"DTSTART;VALUE=DATE:{event_day:%Y%m%d}",
        f"DTEND;VALUE=DATE:{event_day + timedelta(days=1):%Y%m%d}",
        "SUMMARY:THỬ - Một sự kiện có hai cảnh báo",
        f"DESCRIPTION:{escape_ics_text(description)}", "STATUS:CONFIRMED", "TRANSP:TRANSPARENT",
    ]
    for index, alarm in enumerate(alarms, 1):
        seconds = int((alarm.astimezone(VIETNAM) - midnight).total_seconds())
        hours, remainder = divmod(abs(seconds), 3600)
        minutes, seconds_part = divmod(remainder, 60)
        duration = ("-" if seconds < 0 else "") + f"PT{hours}H{minutes}M{seconds_part}S"
        lines.extend([
            "BEGIN:VALARM", "ACTION:DISPLAY",
            f"DESCRIPTION:{escape_ics_text(f'Thử lần {index}: {times[index - 1]} (giờ Việt Nam)')}",
            f"TRIGGER;RELATED=START:{duration}", "END:VALARM",
        ])
    lines.extend(["END:VEVENT", "END:VCALENDAR"])
    return ("\r\n".join(fold_ics_line(line) for line in lines) + "\r\n").encode("utf-8")


TEST_HTML = """<!doctype html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>Thử thông báo Lịch Phụng Vụ</title>
<style>
body{margin:0;background:#f8f5f0;color:#25221d;font:16px/1.65 system-ui,sans-serif}
main{max-width:560px;margin:40px auto;padding:24px;background:white;border:1px solid #e5dfd5;border-radius:16px}
h1{font-size:26px;line-height:1.3}a{color:#7d1a25}
.subscribe{display:block;margin:24px 0;padding:14px;text-align:center;background:#7d1a25;color:white;border-radius:10px;text-decoration:none;font-weight:700}
a:focus-visible{outline:3px solid #b88a37;outline-offset:4px}
li+li{margin-top:8px}.note{font-size:14px;color:#615a50}
@media(max-width:620px){main{margin:20px 12px;padding:20px}}
</style></head><body><main>
<h1>Thử hai thông báo trên iPhone</h1>
<p>Lịch thử có <strong>một sự kiện cả ngày và hai cảnh báo</strong>. Lịch lễ trọng đang đăng ký của bạn giữ nguyên.</p>
<ol>
<li>Bật <strong>Đặt ngày giờ tự động</strong>, dùng múi giờ Việt Nam. Không chỉnh ngày giờ máy để thử.</li>
<li>Bấm đăng ký ngay, rồi bật <strong>Cảnh báo sự kiện</strong> cho lịch “THỬ - Lịch Phụng Vụ”.</li>
<li>Chờ thông báo lúc <strong>{{FIRST}}</strong> và <strong>{{SECOND}}</strong> (giờ Việt Nam), khoảng 5 và 10 phút từ khi mở trang này.</li>
</ol>
<a class="subscribe" href="{{SUBSCRIBE_URL}}">Đăng ký lịch thử trên iPhone</a>
<p class="note">Nếu đã qua giờ nhắc, hãy <a href="/calendar-test">mở lại trang này</a> để tạo lượt thử mới. Mỗi lượt giữ nguyên giờ nhắc khi đồng bộ lại. Thử xong, hủy đăng ký riêng lịch thử.</p>
<p class="note">Lịch thử kiểm tra một sự kiện cả ngày có hai cảnh báo gần nhau; chưa thay thế việc kiểm chứng giờ 20:00 và 07:00 thực tế của lịch lễ trọng.</p>
</main></body></html>"""
