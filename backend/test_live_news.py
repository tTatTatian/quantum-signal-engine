import unittest
from datetime import datetime,timezone
from live_news import parse_rss,fetch_news
class NewsFeedTests(unittest.TestCase):
    def test_parse(self):
        raw=b'<rss><channel><item><title>Rate decision</title><link>https://example.com/news</link><pubDate>Thu, 01 Jan 2026 10:00:00 GMT</pubDate></item></channel></rss>'
        now=datetime(2026,1,1,12,tzinfo=timezone.utc)
        self.assertEqual(len(parse_rss(raw,"fixture",now)),1)
        self.assertEqual(parse_rss(raw,"fixture",now.replace(hour=9)),[])
    def test_unsafe(self):
        with self.assertRaises(ValueError):parse_rss(b'<!DOCTYPE rss><rss/>',"fixture",datetime.now(timezone.utc))
    def test_unknown(self):
        self.assertEqual(fetch_news("unknown")["status"],"NOT_SUPPORTED")
