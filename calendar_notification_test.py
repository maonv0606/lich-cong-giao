"""A separate, repeatable notification test; never writes the main calendar."""

from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from generate_calendar import escape_ics_text, fold_ics_line

VIETNAM = ZoneInfo("Asia/Ho_Chi_Minh")


def build_test_calendar(start_timestamp):
    started = datetime.fromtimestamp(start_timestamp, timezone.utc)
    alarms = [started + timedelta(minutes=minutes) for minutes in (5, 7, 10)]
    # All event start dates are in the future, including when alerts cross midnight.
    # This isolates alerts before an event from alerts on an already-started all-day event.
    event_day = alarms[-1].astimezone(VIETNAM).date() + timedelta(days=1)
    midnight = datetime.combine(event_day, datetime.min.time(), VIETNAM)
    stamp = started.strftime("%Y%m%dT%H%M%SZ")
    times = [alarm.astimezone(VIETNAM).strftime("%H:%M:%S %d/%m/%Y") for alarm in alarms]
    description = (
        f"Đối chứng: {times[0]}. Hai cảnh báo: {times[1]} và {times[2]}. "
        "Giờ Việt Nam. Bật ngày giờ tự động, múi giờ Việt Nam và Cảnh báo sự kiện. "
        "Hủy đăng ký riêng lịch thử sau khi kiểm tra."
    )
    lines = [
        "BEGIN:VCALENDAR", "VERSION:2.0",
        "PRODID:-//Catholic Calendar Vietnam//EN", "CALSCALE:GREGORIAN",
        # This is a plain subscription feed, not an iTIP scheduling message.
        "X-WR-CALNAME:THỬ V2 - Lịch Phụng Vụ (đối chứng)",
        f"X-WR-CALDESC:{escape_ics_text(description)}",
        "X-WR-TIMEZONE:Asia/Ho_Chi_Minh",
    ]
    cases = [
        ("control", "THỬ V2 A - Đối chứng một cảnh báo", [(alarms[0], times[0])]),
        ("double", "THỬ V2 B - Một sự kiện hai cảnh báo", list(zip(alarms[1:], times[1:]))),
    ]
    for case_id, title, case_alarms in cases:
        lines.extend([
            "BEGIN:VEVENT", f"UID:catholic-test-v2-{case_id}-{start_timestamp}@phungvu.vn",
            f"DTSTAMP:{stamp}", f"DTSTART;VALUE=DATE:{event_day:%Y%m%d}",
            f"DTEND;VALUE=DATE:{event_day + timedelta(days=1):%Y%m%d}",
            f"SUMMARY:{escape_ics_text(title)}", f"DESCRIPTION:{escape_ics_text(description)}",
            "STATUS:CONFIRMED", "TRANSP:TRANSPARENT",
        ])
        for alarm, display_time in case_alarms:
            seconds = int((alarm.astimezone(VIETNAM) - midnight).total_seconds())
            hours, remainder = divmod(abs(seconds), 3600)
            minutes, seconds_part = divmod(remainder, 60)
            duration = ("-" if seconds < 0 else "") + f"PT{hours}H{minutes}M{seconds_part}S"
            lines.extend([
                "BEGIN:VALARM", "ACTION:DISPLAY",
                f"DESCRIPTION:{escape_ics_text(f'{title}: {display_time} (giờ Việt Nam)')}",
                f"TRIGGER;RELATED=START:{duration}", "END:VALARM",
            ])
        lines.append("END:VEVENT")
    lines.append("END:VCALENDAR")
    return ("\r\n".join(fold_ics_line(line) for line in lines) + "\r\n").encode("utf-8")


TEST_HTML = """<!doctype html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>Thử thông báo V2 - Lịch Phụng Vụ</title>
<style>
body{margin:0;background:#f8f5f0;color:#25221d;font:16px/1.65 system-ui,sans-serif}
main{max-width:560px;margin:40px auto;padding:24px;background:white;border:1px solid #e5dfd5;border-radius:16px}
h1{font-size:26px;line-height:1.3}a{color:#7d1a25}
.subscribe{display:block;margin:24px 0;padding:14px;text-align:center;background:#7d1a25;color:white;border-radius:10px;text-decoration:none;font-weight:700}
a:focus-visible{outline:3px solid #b88a37;outline-offset:4px}
li+li{margin-top:8px}.note{font-size:14px;color:#615a50}
@media(max-width:620px){main{margin:20px 12px;padding:20px}}
</style></head><body><main>
<h1>Thử thông báo — Bản 2</h1>
<p>Lịch thử có <strong>hai sự kiện cả ngày ở ngày {{EVENT_DAY}}</strong>, nhưng các cảnh báo sẽ đến theo giờ bên dưới. Lịch lễ trọng đang đăng ký của bạn giữ nguyên.</p>
<ol>
<li>Bật <strong>Đặt ngày giờ tự động</strong>, dùng múi giờ Việt Nam. Không chỉnh ngày giờ máy để thử.</li>
<li>Bấm đăng ký ngay, rồi bật <strong>Cảnh báo sự kiện</strong> cho lịch “THỬ V2 - Lịch Phụng Vụ”.</li>
<li>Ghi nhận ba lần nhắc theo giờ Việt Nam:
<ul><li><strong>A — Đối chứng:</strong> {{CONTROL}} (sau khoảng 5 phút).</li>
<li><strong>B — Cảnh báo 1:</strong> {{FIRST}} (sau khoảng 7 phút).</li>
<li><strong>B — Cảnh báo 2:</strong> {{SECOND}} (sau khoảng 10 phút).</li></ul></li>
</ol>
<a class="subscribe" href="{{SUBSCRIBE_URL}}">Đăng ký lịch thử trên iPhone</a>
<p class="note">Nếu đã qua giờ nhắc, hãy <a href="/calendar-test">mở lại trang này</a> để tạo lượt thử mới. Mỗi lượt giữ nguyên giờ nhắc khi đồng bộ lại. Thử xong, hủy đăng ký riêng lịch thử.</p>
<p class="note">Nếu A báo nhưng B không báo hoặc chỉ báo một lần, hãy ghi nhận đúng kết quả để so sánh cách iPhone xử lý một và hai cảnh báo. Các trường hợp còn lại chưa đủ để xác định nguyên nhân.</p>
<p class="note">Đây là phép thử cảnh báo trước khi sự kiện bắt đầu, chưa kiểm chứng được giờ nhắc sau khi bắt đầu ngày lễ (07:00) của lịch chính.</p>
</main></body></html>"""
