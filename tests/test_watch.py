"""No key, no network: a fake model and fake feeds. python -m unittest discover tests"""
import json
import os
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace as NS

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import enforcement_watch as ew  # noqa: E402

NOW = datetime(2026, 12, 29, 6, tzinfo=timezone.utc)
MODEL = "Qwen3.5-4B-Q4_K_M"


def feed(*items):
    rows = "".join(f"<item><title>{t}</title><link>{l}</link><description>{d}</description><pubDate>{p}</pubDate></item>" for t, l, d, p in items)
    return f"<?xml version='1.0'?><rss version='2.0'><channel><title>x</title>{rows}</channel></rss>".encode()


DAY = "Mon, 28 Dec 2026 09:00:00 GMT"
FINE = ("FCA fines Acme £5,000", "https://www.fca.org.uk/a", "Acme was fined £5,000 for late reports.", DAY)
TALK = ("Speech on enforcement", "https://www.fca.org.uk/b", "A speech about sanctions and fines.", DAY)


class Fake:
    """Plays a model: answer(title) returns the form, or raises."""
    def __init__(self, answer):
        self.calls, self.answer = [], answer
        self.messages = NS(create=self.create)

    def create(self, **kw):
        self.calls.append(kw)
        title = kw["messages"][0]["content"].split("Title: ")[1].split("\n")[0]
        return NS(content=[NS(type="tool_use", name="submit_reading", input=self.answer(title))], usage=NS(input_tokens=400, output_tokens=50))


def good(title):
    yes = "fines" in title
    return {"outcome": "fine" if yes else "none", "is_enforcement": yes, "summary": "Acme was fined £5,000 for late reports." if yes else ""}


class Base(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        with open(os.path.join(self.dir, ew.WIDGET), "w") as f:
            f.write("LAST GOOD WIDGET")

    def go(self, answer=good, items=(FINE, TALK), fetch=None):
        self.client = Fake(answer)
        fetch = fetch or (lambda url: feed(*items) if "fca" in url else feed(("Old", "https://x.eu/old", "", "Mon, 01 Jan 2024 09:00:00 GMT")))
        return ew.run(self.client, MODEL, self.dir, self.dir, NOW, fetch)

    def widget(self):
        with open(os.path.join(self.dir, ew.WIDGET), encoding="utf-8") as f:
            return f.read()


class Run(Base):
    def test_publishes_the_action_and_drops_the_speech(self):
        r = self.go()
        self.assertEqual((r["judged"], r["kept"], r["published"]), (2, 1, True))
        self.assertIn("FCA fines Acme £5,000", self.widget())
        self.assertNotIn("Speech", self.widget())

    def test_no_action_keeps_the_last_good_widget(self):
        r = self.go(items=(TALK,))
        self.assertFalse(r["published"])
        self.assertIsNone(r["problem"])
        self.assertEqual(self.widget(), "LAST GOOD WIDGET")

    def test_newest_first_even_in_an_unsorted_feed(self):
        old = [(f"Old {i}", f"https://www.fca.org.uk/o{i}", "", "Mon, 01 Jan 2024 09:00:00 GMT") for i in range(30)]
        self.assertEqual(self.go(items=(*old, FINE))["kept"], 1)

    def test_model_down_publishes_nothing_and_flags_the_run(self):
        def down(title):
            raise TimeoutError("slow")
        r = self.go(answer=down)
        self.assertIn("model errors on 2 of 2", r["problem"])
        self.assertEqual(self.widget(), "LAST GOOD WIDGET")
        self.assertFalse(os.path.exists(os.path.join(self.dir, ew.DECISIONS)))

    def test_all_feeds_down_flags_the_run(self):
        def fetch(url):
            raise OSError("no network")
        self.assertEqual(self.go(fetch=fetch)["problem"], "every feed failed")
        self.assertEqual(self.widget(), "LAST GOOD WIDGET")

    def test_an_invalid_form_is_an_error(self):
        for bad in ({"is_enforcement": "yes"}, {"outcome": "x", "is_enforcement": "true", "summary": ""}, None):
            self.assertEqual(self.go(answer=lambda t, b=bad: b)["errors"], 2)

    def test_an_article_is_read_once(self):
        self.go()
        r = self.go()
        self.assertEqual((r["judged"], len(self.client.calls), r["cards"]), (0, 0, 1))

    def test_article_and_token_caps(self):
        many = [(f"FCA fines Acme {i}", f"https://www.fca.org.uk/{i}", "fined", DAY) for i in range(20)]
        old = ew.MAX_ARTICLES, ew.MAX_RUN_TOKENS
        try:
            ew.MAX_ARTICLES = 5
            r = self.go(items=many)
            self.assertEqual((r["judged"], r["capped"]), (5, True))
            ew.MAX_ARTICLES, ew.MAX_RUN_TOKENS = 60, 900
            r = self.go(items=many)
            self.assertEqual((r["judged"], r["capped"]), (2, True))
        finally:
            ew.MAX_ARTICLES, ew.MAX_RUN_TOKENS = old

    def test_the_request_is_bounded_and_forced(self):
        self.go()
        call = self.client.calls[0]
        self.assertEqual(call["max_tokens"], 300)
        self.assertEqual(call["tool_choice"], {"type": "tool", "name": "submit_reading"})
        self.assertNotIn("temperature", call)

    def test_the_log_answers_the_2_production_questions(self):
        self.go()
        with open(os.path.join(self.dir, ew.RUNS), encoding="utf-8") as f:
            line = json.loads(f.read().splitlines()[-1])
        for k in ("trace_id", "error_share", "cost_usd", "worst_article_usd", "tokens_in", "tokens_out"):
            self.assertIn(k, line)

    def test_an_article_with_no_date_is_never_shown_as_today_by_the_regulator(self):
        r = self.go(items=(("FCA fines Acme", "https://www.fca.org.uk/a", "fined", ""),))
        self.assertEqual(r["kept"], 1)
        with open(os.path.join(self.dir, ew.DECISIONS), encoding="utf-8") as f:
            self.assertIsNone(list(json.load(f).values())[0]["published"])


class Rules(unittest.TestCase):
    A = {"title": "FCA fines Acme £5,000", "text": "Acme was fined £5,000."}

    def test_a_figure_not_in_the_article_is_never_published(self):
        kept, summary, why = ew.decide(self.A, {"outcome": "fine", "is_enforcement": True, "summary": "Acme was fined £9,000,000."})
        self.assertTrue(kept)
        self.assertEqual(summary, "Acme was fined £5,000.")
        self.assertIn("replaced", why)

    def test_no_sanction_word_no_card(self):
        kept, _, why = ew.decide({"title": "New chair appointed", "text": "Ms Doe joins."}, {"outcome": "ban", "is_enforcement": True, "summary": "x"})
        self.assertFalse(kept)
        self.assertIn("code", why)

    def test_charged_is_not_a_sanction(self):
        a = {"title": "FCA charges Mr Doe", "text": "He was fined and banned in 2008."}
        self.assertFalse(ew.decide(a, {"outcome": "charged", "is_enforcement": True, "summary": "Mr Doe was charged."})[0])

    def test_a_court_shutdown_is_a_sanction(self):
        a = {"title": "FCA secures court order to shut down Acme Limited", "text": ""}
        self.assertTrue(ew.decide(a, {"outcome": "court order to shut down Acme Limited", "is_enforcement": True, "summary": "A court shut down Acme Limited."})[0])

    def test_feed_text_is_escaped(self):
        card = {"source": "fca", "title": "<img src=x onerror=alert(1)>", "link": "https://www.fca.org.uk/a", "summary": "<script>alert(1)</script>", "published": "2026-12-28", "seen": "2026-12-29"}
        page = ew.render([card], NOW, MODEL)
        self.assertNotIn("<script>alert", page)
        self.assertNotIn("<img src=x", page)

    def test_only_web_links(self):
        self.assertIsNone(ew.safe_link("javascript:alert(1)"))
        self.assertIsNone(ew.safe_link('https://x.eu/"onclick="x'))
        self.assertEqual(ew.safe_link("https://x.eu/a?m=RSS feeds&c=Communiqués"), "https://x.eu/a?m=RSS%20feeds&c=Communiqu%C3%A9s")
        self.assertEqual(ew.safe_link(" https://x.eu/a \n"), "https://x.eu/a")
        self.assertEqual(ew.safe_link("https://x.eu/a?b=1"), "https://x.eu/a?b=1")

    def test_the_3_date_formats(self):
        self.assertEqual(ew.stamp_of({"published": "x", "published_parsed": (2026, 12, 28, 17, 51)}), (2026, 12, 28))
        self.assertEqual(ew.stamp_of({"published": "Tuesday, December 29, 2026 - 10:00"}), (2026, 12, 29))
        self.assertEqual(ew.stamp_of({"summary": "&lt;span&gt;Moody's fined&lt;/span&gt; 02 July 2026"}), (2026, 7, 2))
        self.assertEqual(ew.stamp_of({"summary": '<time class="x" datetime="2026-12-18T09:00:00Z">18 December 2026</time> Reply by 19 February 2027'}), (2026, 12, 18))
        self.assertIsNone(ew.stamp_of({"summary": "No date here"}))

    def test_clean_removes_double_encoded_tags(self):
        self.assertEqual(ew.clean("&amp;lt;b&amp;gt;Fine&amp;lt;/b&amp;gt; &lt;div class=x&gt;of 5"), "Fine of 5")

    def test_cost(self):
        self.assertEqual(ew.cost_of("claude-haiku-5-5", 1_000_000, 1_000_000), 0.6)
        self.assertIsNone(ew.cost_of("unknown", 1, 1))


if __name__ == "__main__":
    unittest.main()
