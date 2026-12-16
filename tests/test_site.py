import os
import re
import unittest
from html.parser import HTMLParser
from urllib.parse import urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ["en", "cs", "de", "es", "fa", "fr", "he", "id", "it", "pl", "pt",
         "pt-br", "ru", "sv", "tr", "uk", "vi", "zh-cn"]

# Source prose from nohello.net/en (typos kept on purpose).
EXPECTED = [
    "please don't say just hello in chat",
    "Imagine calling someone on the phone, going hello! then putting them on hold... 🤦‍♀️",
    "Keith 2:15 PM hi", "Tim 2:19 PM ...?",
    "Keith 2:20 PM what time was taht thing again?", "Tim 2:20 PM oh - 3:30 mate",
    "Dawn 2:15 PM Hiya! What time was that thing?", "Tim 2:15 PM hey, 3:30",
    "Dawn 2:15 PM Ta - seeya then!", "Tim 2:16 PM 👌 np",
    "Note that Keith could have got his answer minutes sooner, and needn't have kept Tim waiting. In fact, Tim could have started thinking about the question right away!",
    "People who do this are generally trying to be polite by not jumping right into the request, like one would in person or on the phone - and that's great! But it's 2022 and chat is neither of those things. For most people, typing is much slower than talking. So despite best intentions, you're actually just making the other person wait for you to phrase your question, which is lost productivity (and kinda annoying).",
    "The same goes for:",
    '"Hello, are you around?" "hi sophie - quick question." "You got a sec?" "yt?" "ping" etc.',
    "Just ask the question! 😫",
    'If you feel it\'s a bit brusque to simply say "Hi" and ask the question, you can still preface your message with as many pleasantries as you see fit.',
    "For example:",
    '"hey man, what\'s up? also, any idea when that thing\'s due?" "Hi there! Hope you\'re well. I\'m after the latest deck, when you get a sec :)" "hey, if you\'re not busy, could you update those NFRs?" etc.',
    'It may seem trivial, but asking your question before getting that initial salutatory reply also allows for asynchronous communication. If the other party is away, and you leave before they come back, they can still answer your question, instead of just staring at a "Hello" and wondering what they missed.',
    "When done right - everyone's happy! 🎉",
    "This is kinda only half serious (kinda 👀) so please don't get mad at the person who sent you here.",
    'That said, if you see this sites URL as someone\'s status/bio, be prepared to be ignored if you only say "Hello!"',
    "Based on the wonderful nohello.com. Avatars taken from The Office. Open-source on GitHub.",
]


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.text, self.refs, self.imgs, self.tags, self.links, self.langs = [], [], [], [], [], []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.append(tag)
        if tag == "img":
            self.imgs.append(a)
        if tag == "a":
            self.links.append(a.get("href", ""))
            if "hreflang" in a:
                self.langs.append((a["hreflang"], a["href"]))
        for key in ("href", "src", "srcset"):
            if key in a:
                self.refs.append((tag, a.get("rel"), a[key]))

    def handle_data(self, data):
        self.text.append(data)


class SiteTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.path.join(ROOT, "index.html"), encoding="utf-8") as f:
            cls.html = f.read()
        cls.page = Page()
        cls.page.feed(cls.html)
        cls.body = re.sub(r"\s+", " ", "".join(cls.page.text))

    def test_source_prose_and_examples(self):
        for s in EXPECTED:
            self.assertIn(s, self.body)

    def test_static_strike_headline(self):
        self.assertRegex(self.html, r'<h1 class="name">no <span class="strike">hello</span></h1>')

    def test_semantics(self):
        for tag in ("main", "footer"):
            self.assertIn(tag, self.page.tags)
        self.assertIn('<a class="skip" href="#main">', self.html)
        self.assertIn('id="main"', self.html)

    def test_no_scripts_or_trackers(self):
        self.assertNotIn("script", self.page.tags)
        for bad in ("typed.js", "cloudflareinsights", "localStorage", "googletagmanager"):
            self.assertNotIn(bad, self.html)

    def test_eight_avatars_with_alt(self):
        self.assertEqual(len(self.page.imgs), 8)
        for img in self.page.imgs:
            self.assertTrue(img.get("alt"))

    def test_local_refs_relative_and_exist(self):
        for tag, rel, ref in self.page.refs:
            if urlparse(ref).scheme or ref.startswith("#") or rel == "canonical":
                continue
            self.assertFalse(ref.startswith("/"), ref)
            self.assertTrue(os.path.isfile(os.path.join(ROOT, ref)), ref)

    def test_canonical(self):
        self.assertIn('<link rel="canonical" href="https://git.marcuschiu.com/nohello/">', self.html)

    def test_language_links_upstream(self):
        self.assertEqual(self.page.langs, [(l, f"https://nohello.net/{l}/") for l in LANGS])

    def test_footer_attribution(self):
        self.assertIn("English adaptation is by Marcus Chiu", self.body)
        self.assertIn("https://github.com/nohello-net/site", self.page.links)
        self.assertIn("https://github.com/TheRealMarcusChiu/nohello", self.page.links)


if __name__ == "__main__":
    unittest.main()
