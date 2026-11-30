"""A separate, repeatable notification test; never writes the main calendar."""

from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from generate_calendar import escape_ics_text, fold_ics_line

VIETNAM = ZoneInfo("Asia/Ho_Chi_Minh")


def build_test_calendar(start_timestamp):
    """Keep V2 links reproducible for existing test subscriptions."""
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


def build_timed_test_calendar(start_timestamp):
    """V3: one future timed event with exactly one reminder before its start."""
    created = datetime.fromtimestamp(start_timestamp, timezone.utc)
    event_start = created + timedelta(minutes=15)
    event_end = event_start + timedelta(minutes=15)
    alarm_at = event_start - timedelta(minutes=5)
    display_start = event_start.astimezone(VIETNAM).strftime("%H:%M:%S %d/%m/%Y")
    display_alarm = alarm_at.astimezone(VIETNAM).strftime("%H:%M:%S %d/%m/%Y")
    description = (
        f"Bắt đầu: {display_start}. Cảnh báo: {display_alarm}, trước sự kiện 5 phút. "
        "Giờ Việt Nam. Đây là phép thử đăng ký bằng webcal, dùng ngày giờ tự động. "
        "Bật Cảnh báo sự kiện cho riêng lịch THỬ V3."
    )
    lines = [
        "BEGIN:VCALENDAR", "VERSION:2.0",
        "PRODID:-//Catholic Calendar Vietnam//EN", "CALSCALE:GREGORIAN",
        "X-WR-CALNAME:THỬ V3 - Một sự kiện có giờ",
        f"X-WR-CALDESC:{escape_ics_text(description)}",
        "X-WR-TIMEZONE:Asia/Ho_Chi_Minh",
        "BEGIN:VEVENT", f"UID:catholic-test-v3-timed-{start_timestamp}@phungvu.vn",
        f"DTSTAMP:{created:%Y%m%dT%H%M%SZ}",
        f"DTSTART:{event_start:%Y%m%dT%H%M%SZ}",
        f"DTEND:{event_end:%Y%m%dT%H%M%SZ}",
        "SUMMARY:THỬ V3 - Nhắc trước sự kiện 5 phút",
        f"DESCRIPTION:{escape_ics_text(description)}",
        "STATUS:CONFIRMED", "TRANSP:TRANSPARENT",
        "BEGIN:VALARM", "ACTION:DISPLAY",
        f"DESCRIPTION:{escape_ics_text(f'THỬ V3: cảnh báo lúc {display_alarm} (giờ Việt Nam)')}",
        "TRIGGER;RELATED=START:-PT5M", "END:VALARM", "END:VEVENT", "END:VCALENDAR",
    ]
    return ("\r\n".join(fold_ics_line(line) for line in lines) + "\r\n").encode("utf-8")


TEST_HTML = """<!doctype html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>Thử thông báo V3 - Lịch Phụng Vụ</title>
<style>
body{margin:0;background:#f8f5f0;color:#25221d;font:16px/1.65 system-ui,sans-serif}
main{max-width:560px;margin:40px auto;padding:24px;background:white;border:1px solid #e5dfd5;border-radius:16px}
h1{font-size:26px;line-height:1.3}a{color:#7d1a25}
.subscribe{display:block;margin:24px 0;padding:14px;text-align:center;background:#7d1a25;color:white;border-radius:10px;text-decoration:none;font-weight:700}
a:focus-visible{outline:3px solid #b88a37;outline-offset:4px}
li+li{margin-top:8px}.note{font-size:14px;color:#615a50}
@media(max-width:620px){main{margin:20px 12px;padding:20px}}
</style></head><body><main>
<h1>Thử thông báo — Bản 3</h1>
<p>Một sự kiện có giờ bắt đầu cụ thể và chỉ một cảnh báo trước 5 phút. Lịch lễ trọng đang đăng ký của bạn giữ nguyên.</p>
<p><strong>Sự kiện bắt đầu:</strong> {{EVENT_START}} (giờ Việt Nam), sau khoảng 15 phút từ lúc mở trang.</p>
<p><strong>Thông báo dự kiến:</strong> {{ALARM_TIME}} (giờ Việt Nam), sau khoảng 10 phút từ lúc mở trang.</p>
<ol>
<li>Bật <strong>Đặt ngày giờ tự động</strong>, dùng múi giờ Việt Nam. Không chỉnh ngày giờ máy để thử.</li>
<li>Bấm nút bên dưới. iPhone phải hiện <strong>Đăng ký</strong>. Nếu hiện “Thêm tất cả”, bạn đang nhập file; hãy báo lại vì đó là cách thêm khác.</li>
<li>Bật <strong>Cảnh báo sự kiện</strong> cho riêng lịch “THỬ V3 - Một sự kiện có giờ”, rồi chờ đúng giờ thông báo ghi trên trang.</li>
</ol>
<a class="subscribe" href="{{SUBSCRIBE_URL}}">Đăng ký lịch thử V3 trên iPhone</a>
<p class="note">Nếu đã qua giờ nhắc, hãy <a href="/calendar-test">mở lại trang này</a> để tạo lượt thử mới. Mỗi lượt giữ nguyên giờ nhắc khi đồng bộ lại. Thử xong, hủy đăng ký riêng lịch thử.</p>
<p class="note">Phép thử này chỉ kiểm tra thông báo qua lịch đăng ký với một sự kiện có giờ và một cảnh báo. Sau khi xác nhận báo được mới kiểm tra tiếp sự kiện cả ngày hoặc hai cảnh báo.</p>
</main></body></html>"""
