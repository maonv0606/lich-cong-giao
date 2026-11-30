import re
import tempfile
import unittest
from datetime import date, datetime, timedelta
from pathlib import Path
from unittest.mock import patch

from aiohttp.test_utils import TestClient, TestServer

import app
import generate_calendar as calendar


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

    async def test_2027_feed_and_preview_have_the_same_25_events(self):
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
            self.assertEqual(len(preview_dates), 25)
            self.assertEqual(set(preview_dates), expected_dates)
            titles = {ev['date_str']: ev['clean_title'] for ev in events}
            self.assertEqual(titles['28/3/2027'], 'Chúa Nhật Lễ Phục Sinh')
            self.assertEqual(titles['5/4/2027'], 'Lễ Truyền Tin')
            self.assertEqual(titles['6/5/2027'], 'Lễ Thăng Thiên')
            self.assertIn('Dũng Lạc', titles['14/11/2027'])


if __name__ == "__main__":
    unittest.main()
