import re
import tempfile
import unittest
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from aiohttp.test_utils import TestClient, TestServer

import app
import generate_calendar as calendar
from web_calendar import GCatholicParser, import_calendar, is_ordinary_celebration
from calendar_notification_test import VIETNAM, build_test_calendar, build_timed_test_calendar


class CalendarFeedTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.output = Path(self.temp.name) / "calendar.ics"
        self.event = {
            "date": date(2027, 1, 1),
            "summary": "LỄ TRỌNG: Đức Mẹ, Mẹ Thiên Chúa",
            "description": "Bài đọc và lời nhắc",
            "needs_alarm": True,
            "is_solemnity": True,
            "is_feast": False,
            "is_sunday": False,
        }

    def generate(self):
        calendar.generate_ics([self.event], self.output)
        return self.output.read_bytes().decode("utf-8")

    def test_all_day_alarms_fire_at_advertised_times_across_year_boundary(self):
        content = self.generate()
        self.assertIn("DTSTART;VALUE=DATE:20270101\r\n", content)
        self.assertIn("DTEND;VALUE=DATE:20270102\r\n", content)
        start = datetime(2027, 1, 1)
        offsets = re.findall(r"^TRIGGER;RELATED=START:(-?)PT(\d+)H\r?$", content, re.M)
        times = [start + timedelta(hours=int(hours) * (-1 if sign else 1))
                 for sign, hours in offsets]
        self.assertEqual(times, [datetime(2026, 12, 31, 20), datetime(2027, 1, 1, 7)])

    def test_uid_survives_regeneration_and_title_updates(self):
        first = re.search(r"^UID:(.+)\r?$", self.generate(), re.M).group(1)
        self.event["summary"] = "Tên lễ đã cập nhật"
        second = re.search(r"^UID:(.+)\r?$", self.generate(), re.M).group(1)
        self.assertEqual(first, second)

    def test_alarm_switches_and_event_eligibility(self):
        with patch.object(calendar, "REMIND_EVENING_BEFORE", False):
            content = self.generate()
            self.assertEqual(content.count("BEGIN:VALARM"), 1)
            self.assertIn("TRIGGER;RELATED=START:PT7H", content)
        with patch.object(calendar, "REMIND_MORNING_OF_FEAST", False):
            content = self.generate()
            self.assertEqual(content.count("BEGIN:VALARM"), 1)
            self.assertIn("TRIGGER;RELATED=START:-PT4H", content)
        self.event["is_solemnity"] = False
        self.assertEqual(self.generate().count("BEGIN:VALARM"), 1)
        self.event["needs_alarm"] = False
        self.assertNotIn("BEGIN:VALARM", self.generate())


class CalendarHTTPTests(unittest.IsolatedAsyncioTestCase):
    async def test_subscription_preserves_calendar_bytes_and_alarm_data(self):
        with tempfile.TemporaryDirectory() as directory:
            feed = Path(directory) / "calendar.ics"
            events = [ev for ev in app.current_events if ev["is_solemnity"]]
            self.assertTrue(events)
            calendar.generate_ics(events, feed)
            expected = feed.read_bytes()
            client = TestClient(TestServer(app.make_app()))
            with patch.object(app, "ICS_FILE", str(feed)):
                async with client:
                    response = await client.get("/calendar.ics")
                    self.assertEqual(response.status, 200)
                    self.assertEqual(response.content_type, "text/calendar")
                    body = await response.read()
                    self.assertEqual(body, expected)
                    self.assertNotIn(b"\n", body.replace(b"\r\n", b""))
                    self.assertTrue(all(len(line) <= 75 for line in body.split(b"\r\n")))
                    self.assertEqual(body.count(b"BEGIN:VALARM"), 2 * len(events))

    async def test_2027_feed_stays_limited_while_web_displays_full_year(self):
        expected_dates = {
            '20270101', '20270103', '20270319', '20270328', '20270329',
            '20270330', '20270331', '20270401', '20270402', '20270403',
            '20270405', '20270506', '20270516', '20270523', '20270530',
            '20270604', '20270624', '20270629', '20270815', '20271003',
            '20271101', '20271114', '20271121', '20271208', '20271225',
        }
        async with TestClient(TestServer(app.make_app())) as client:
            response = await client.get('/calendar.ics')
            self.assertEqual(response.status, 200)
            feed = await response.text()
            dates = re.findall(r'^DTSTART;VALUE=DATE:(\d{8})\r?$', feed, re.M)
            self.assertEqual(len(dates), 25)
            self.assertEqual(set(dates), expected_dates)
            self.assertEqual(feed.count('TRIGGER;RELATED=START:-PT4H'), 25)
            self.assertEqual(feed.count('TRIGGER;RELATED=START:PT7H'), 25)
            events_response = await client.get('/api/events')
            self.assertEqual(events_response.status, 200)
            events = await events_response.json()
            preview_dates = [datetime.strptime(ev['date_str'], '%d/%m/%Y').strftime('%Y%m%d')
                             for ev in events]
            self.assertEqual(len(preview_dates), 365)
            self.assertEqual(len(set(preview_dates)), 365)
            self.assertTrue(set(preview_dates).issuperset(expected_dates))
            self.assertTrue(all(value.startswith('2027') for value in preview_dates))
            subscription_dates = {
                datetime.strptime(ev['date_str'], '%d/%m/%Y').strftime('%Y%m%d')
                for ev in events if ev['in_subscription']
            }
            self.assertEqual(subscription_dates, expected_dates)
            titles = {ev['date_str']: ev['clean_title'] for ev in events}
            self.assertEqual(titles['28/3/2027'], 'Chúa Nhật Lễ Phục Sinh')
            self.assertEqual(titles['5/4/2027'], 'Lễ Truyền Tin')
            self.assertEqual(titles['6/5/2027'], 'Lễ Thăng Thiên')
            self.assertIn('Dũng Lạc', titles['14/11/2027'])
            days = {ev['date_str']: ev for ev in events}
            self.assertEqual(days['4/1/2027']['clean_title'], 'Thứ Hai sau Lễ Hiển Linh')
            self.assertFalse(days['4/1/2027']['in_subscription'])
            self.assertTrue(days['2/2/2027']['is_feast'])
            self.assertEqual(days['21/1/2027']['rank'], 'Lễ nhớ')
            self.assertEqual(len(days['20/1/2027']['celebrations']), 3)
            self.assertEqual(days['10/2/2027']['season'], 'Mùa Chay')
            self.assertEqual(days['10/2/2027']['colors'], ['(Tm)'])

    async def test_web_changes_cannot_add_subscription_events(self):
        async with TestClient(TestServer(app.make_app())) as client:
            before = await (await client.get('/calendar.ics')).read()
            with patch.object(app, 'current_web_events', []):
                self.assertEqual(await (await client.get('/api/events')).json(), [])
                after = await (await client.get('/calendar.ics')).read()
            self.assertEqual(before, after)


class WebCalendarImportTests(unittest.TestCase):
    def test_ordinary_days_are_hidden_without_hiding_named_or_ranked_celebrations(self):
        cases = [
            ('Thứ Hai sau Lễ Hiển Linh', '', True),
            ('Thứ Tư trong tuần thứ Hai Mùa Quanh Năm', '', True),
            ('17 tháng 12 Mùa Vọng', '', True),
            ('Ngày thứ bẩy trong tuần Bát Nhật Lễ Giáng Sinh', '', True),
            ('Thứ Hai trong tuần Bát Nhật Lễ Phục Sinh', 'T', False),
            ('Thứ Tư Lễ Tro', '', False),
            ('Thứ Năm Tuần Thánh', '', False),
            ('Chúa Nhật thứ Hai Mùa Quanh Năm', '', False),
            ('Thánh Pha-bi-a-nô, giáo hoàng, tử đạo', 'n', False),
        ]
        for title, rank, expected in cases:
            with self.subTest(title=title):
                self.assertEqual(is_ordinary_celebration({'title': title, 'rank_code': rank}), expected)

    def test_shared_date_rows_preserve_optional_memorials_and_their_colors(self):
        parser = GCatholicParser(2027)
        parser.feed('''<table>
          <tr><td><div class="season">Mùa Quanh Năm</div></td></tr>
          <tr id="0120"><td rowspan="3">20</td><td rowspan="3">Thứ Tư</td></tr>
          <tr><td></td><td><p class="indent"><span class="feastg"></span>Ngày thường</p></td></tr>
          <tr><td><a title="Lễ nhớ tùy ý">n</a></td>
              <td><p class="indent"><span class="feastr"></span>Thánh <a>Pha-bi-a-nô</a>, tử đạo</p></td></tr>
          <tr><td><div class="season">Mùa Chay</div></td></tr>
          <tr id="0210"><td>10</td><td>Thứ Tư</td><td></td>
              <td><p class="indent"><span class="feastv"></span>Thứ Tư Lễ Tro</p></td></tr>
        </table>''')
        self.assertEqual(len(parser.days), 2)
        first, second = parser.days
        self.assertEqual(first['season'], 'Mùa Quanh Năm')
        self.assertEqual(first['celebrations'], [
            {'title': 'Ngày thường', 'rank_code': '', 'colors': ['(X)']},
            {'title': 'Thánh Pha-bi-a-nô, tử đạo', 'rank_code': 'n', 'colors': ['(Đ)']},
        ])
        self.assertEqual(second['season'], 'Mùa Chay')
        self.assertEqual(second['date'], '2027-02-10')

    def test_incomplete_source_is_rejected_before_replacing_web_data(self):
        with self.assertRaisesRegex(ValueError, 'every date'):
            import_calendar('<table><tr id="0101"><td>1</td></tr></table>')


class NotificationTestFeedTests(unittest.IsolatedAsyncioTestCase):
    def alarm_times(self, body):
        content = body.decode('utf-8')
        day = datetime.strptime(re.search(r'DTSTART;VALUE=DATE:(\d{8})', content)[1], '%Y%m%d')
        midnight = day.replace(tzinfo=VIETNAM)
        offsets = re.findall(r'TRIGGER;RELATED=START:(-?)PT(\d+)H(\d+)M(\d+)S', content)
        return [midnight + (-1 if sign else 1) * timedelta(hours=int(hours), minutes=int(minutes), seconds=int(seconds))
                for sign, hours, minutes, seconds in offsets]

    async def test_page_creates_timed_v3_subscription_with_one_alarm(self):
        started = datetime(2026, 11, 30, 6, 12, 0, tzinfo=timezone.utc)
        async with TestClient(TestServer(app.make_app())) as client:
            before = await (await client.get('/calendar.ics')).read()
            with patch('app.datetime', wraps=datetime) as clock:
                clock.now.return_value = started
                page = await client.get('/calendar-test')
                html = await page.text()
            self.assertEqual(page.status, 200)
            self.assertIn('webcal://', html)
            self.assertIn('calendar-test.ics?start=', html)
            self.assertIn('13:27:00 30/11/2026', html)
            self.assertIn('13:22:00 30/11/2026', html)
            self.assertIn('&amp;v=3', html)
            self.assertNotIn('{{', html)
            timestamp = re.search(r'calendar-test\.ics\?start=(\d+)', html)[1]
            self.assertEqual(int(timestamp), int(started.timestamp()))
            feed_url = '/calendar-test.ics?start=' + timestamp + '&v=3'
            response = await client.get(feed_url)
            self.assertEqual(response.status, 200)
            self.assertEqual(response.content_type, 'text/calendar')
            body = await response.read()
            self.assertIn('Bản 3', html)
            self.assertIn('Đăng ký', html)
            self.assertEqual(body.count(b'BEGIN:VEVENT'), 1)
            self.assertEqual(body.count(b'BEGIN:VALARM'), 1)
            self.assertNotIn(b'METHOD:', body)
            self.assertNotIn(b'VALUE=DATE', body)
            self.assertIn(b'DTSTART:20261130T062700Z', body)
            self.assertIn(b'DTEND:20261130T064200Z', body)
            self.assertIn(b'TRIGGER;RELATED=START:-PT5M', body)
            self.assertNotIn(b'\n', body.replace(b'\r\n', b''))
            self.assertTrue(all(len(line) <= 75 for line in body.split(b'\r\n')))
            # A calendar refresh must not move the alerts to another future time.
            repeated = await (await client.get(feed_url)).read()
            self.assertEqual(body, repeated)
            self.assertEqual(before, await (await client.get('/calendar.ics')).read())

    async def test_new_session_has_a_new_uid_and_invalid_links_are_rejected(self):
        async with TestClient(TestServer(app.make_app())) as client:
            first = await (await client.get('/calendar-test.ics?start=1796020000&v=3')).text()
            second = await (await client.get('/calendar-test.ics?start=1796020060&v=3')).text()
            self.assertNotEqual(re.search(r'UID:(.+)', first)[1], re.search(r'UID:(.+)', second)[1])
            for query in ('', '?start=invalid', '?start=999999999999999999999999999', '?start=1796020000&v=unknown'):
                response = await client.get('/calendar-test.ics' + query)
                self.assertEqual(response.status, 400)

    async def test_future_event_dates_and_alert_times_survive_midnight(self):
        started = datetime(2026, 12, 31, 23, 52, 0, tzinfo=VIETNAM)
        body = build_test_calendar(int(started.timestamp()))
        self.assertIn(b'DTSTART;VALUE=DATE:20270102', body)
        self.assertEqual(body.count(b'TRIGGER;RELATED=START:-PT'), 3)
        self.assertEqual(self.alarm_times(body), [started + timedelta(minutes=minutes) for minutes in (5, 7, 10)])

    async def test_existing_v2_links_keep_their_all_day_events(self):
        async with TestClient(TestServer(app.make_app())) as client:
            for suffix in ('', '&v=2'):
                response = await client.get('/calendar-test.ics?start=1796020000' + suffix)
                self.assertEqual(response.status, 200)
                body = await response.read()
                self.assertEqual(body.count(b'BEGIN:VEVENT'), 2)
                self.assertEqual(body.count(b'BEGIN:VALARM'), 3)
                self.assertIn(b'UID:catholic-test-v2-', body)
                self.assertIn(b'DTSTART;VALUE=DATE:', body)

    async def test_timed_v3_start_and_alarm_cross_local_midnight_and_utc_year_end(self):
        cases = [datetime(2026, 11, 30, 23, 52, tzinfo=VIETNAM),
                 datetime(2026, 12, 31, 23, 52, tzinfo=timezone.utc)]
        for started in cases:
            with self.subTest(started=started):
                body = build_timed_test_calendar(int(started.timestamp()))
                text = body.decode('utf-8')
                event_start = datetime.strptime(re.search(r'DTSTART:(\d{8}T\d{6}Z)', text)[1], '%Y%m%dT%H%M%SZ').replace(tzinfo=timezone.utc)
                event_end = datetime.strptime(re.search(r'DTEND:(\d{8}T\d{6}Z)', text)[1], '%Y%m%dT%H%M%SZ').replace(tzinfo=timezone.utc)
                self.assertEqual(event_start, started + timedelta(minutes=15))
                self.assertEqual(event_end - event_start, timedelta(minutes=15))
                self.assertEqual(event_start - timedelta(minutes=5), started + timedelta(minutes=10))
                self.assertEqual(body.count(b'BEGIN:VALARM'), 1)
                self.assertIn(b'TRIGGER;RELATED=START:-PT5M', body)


if __name__ == "__main__":
    unittest.main()
