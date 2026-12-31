#!/usr/bin/env python3
"""Check localized community pages and the date/link contract of news listings."""
from datetime import date
from html.parser import HTMLParser
from pathlib import Path
import re
import sys
from urllib.parse import urljoin

WEEKDAYS = {
    'ar': 'الاثنين الثلاثاء الأربعاء الخميس الجمعة السبت الأحد',
    'bn': 'সোমবার মঙ্গলবার বুধবার বৃহস্পতিবার শুক্রবার শনিবার রবিবার',
    'de': 'Montag Dienstag Mittwoch Donnerstag Freitag Samstag Sonntag',
    'en': 'Monday Tuesday Wednesday Thursday Friday Saturday Sunday',
    'es': 'lunes martes miércoles jueves viernes sábado domingo',
    'fr': 'lundi mardi mercredi jeudi vendredi samedi dimanche',
    'hi': 'सोमवार मंगलवार बुधवार गुरुवार शुक्रवार शनिवार रविवार',
    'id': 'Senin Selasa Rabu Kamis Jumat Sabtu Minggu',
    'ja': '月曜日 火曜日 水曜日 木曜日 金曜日 土曜日 日曜日',
    'pt': 'segunda-feira terça-feira quarta-feira quinta-feira sexta-feira sábado domingo',
    'ru': 'понедельник вторник среда четверг пятница суббота воскресенье',
    'tr': 'Pazartesi Salı Çarşamba Perşembe Cuma Cumartesi Pazar',
    'ur': 'پیر منگل بدھ جمعرات جمعہ ہفتہ اتوار',
    'zh': '星期一 星期二 星期三 星期四 星期五 星期六 星期日',
}
BETA = 'https://testflight.apple.com/join/uafHyyQZ'
SOCIAL_LINKS = {
    'YouTube': 'https://www.youtube.com/@FiveRaysAI',
    'Instagram': 'https://www.instagram.com/fiveraysai/',
}
ARTICLE = 'news/2026/12/25-xieqi-iphone-beta.html'
SLOFOX_SCREENS = tuple(f'/assets/slofox/{name}.jpg' for name in ('classic-talk', 'classic-demo', 'shorts-talk', 'shorts-demo'))


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.base = ''
        self.main = False
        self.header = False
        self.header_nav = False
        self.footer = False
        self.news_section = False
        self.in_section_heading = False
        self.links = []
        self.images = []
        self.main_link = None
        self.nav_links = []
        self.social_nav = []
        self.social_footer = []
        self.items = []
        self.item = None
        self.feed(path.read_text(encoding='utf-8'))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'main':
            self.main = True
            self.news_section = self.base.endswith('/news/')
        elif tag == 'header':
            self.header = True
        elif tag == 'footer':
            self.footer = True
        elif tag == 'nav' and self.header:
            self.header_nav = 'primary-nav' in attrs.get('class', '').split()
        elif tag == 'h2' and self.main:
            self.news_section = False
            self.in_section_heading = True
        elif tag == 'base':
            self.base = attrs['href']
        elif tag == 'li' and self.main and self.news_section:
            self.item = []
        elif tag == 'a' and 'href' in attrs:
            resolved = urljoin(self.base, attrs['href'])
            if self.main:
                self.links.append(resolved)
                self.main_link = resolved
                if self.in_section_heading and resolved == urljoin(self.base, 'news/'):
                    self.news_section = True
            elif self.header_nav and attrs.get('data-label') == 'community':
                self.nav_links.append(resolved)
            if self.header_nav:
                self.social_nav.append(resolved)
            if self.footer:
                self.social_footer.append(resolved)
            if self.item is not None:
                self.item.append(resolved)

        elif tag == 'img' and self.main and 'src' in attrs:
            self.images.append((urljoin(self.base, attrs['src']), attrs.get('alt', ''), self.main_link))

    def handle_data(self, data):
        if self.item is not None:
            self.item.append(data)

    def handle_endtag(self, tag):
        if tag == 'a':
            self.main_link = None
        elif tag == 'main':
            self.main = False
        elif tag == 'header':
            self.header = False
            self.header_nav = False
        elif tag == 'footer':
            self.footer = False
        elif tag == 'nav':
            self.header_nav = False
        elif tag == 'h2':
            self.in_section_heading = False
        elif tag == 'li' and self.item is not None:
            if any(re.fullmatch(r'/[^/]+/news/\d{4}/\d{2}/\d{2}-.+\.html', value)
                   for value in self.item):
                self.items.append(self.item)
            self.item = None

    def require_social_links(self):
        for name, url in SOCIAL_LINKS.items():
            if (self.social_nav.count(url), self.social_footer.count(url)) != (1, 1):
                raise ValueError(f'{self.base}: expected one {name} link in the primary navigation and footer')

    def require_slofox_screenshots(self):
        pictures = [item for item in self.images if item[0].startswith('/assets/slofox/')]
        if tuple(src for src, _, _ in pictures) != SLOFOX_SCREENS:
            raise ValueError(f'{self.base}: expected exactly four ordered Slofox screenshots')
        for src, alt, link in pictures:
            if not alt.strip() or link != src or self.links.count(src) != 1:
                raise ValueError(f'{self.base}: screenshot requires alt text and its own full-size link: {src}')

    def require_links(self, *expected):
        for link in expected:
            if link not in self.links:
                raise ValueError(f'{self.base}: missing content link {link}')


def verify(site, source):
    for lang, weekdays in WEEKDAYS.items():
        prefix = f'/{lang}/'
        for path in (source / lang).rglob('*.md'):
            rendered = site / lang / path.relative_to(source / lang).with_suffix('.html')
            Page(rendered).require_social_links()
        pages = {
            name: Page(site / lang / name)
            for name in ('index.html', 'news/index.html', 'community/index.html',
                         'community/iphone-testers.html', 'projects/xieqi.html', 'projects/slofox.html', ARTICLE)
        }
        community = prefix + 'community/'
        guide = community + 'iphone-testers.html'
        article = prefix + ARTICLE
        game = prefix + 'projects/xieqi.html'
        for name, page in pages.items():
            if community not in page.nav_links:
                raise ValueError(f'{lang}/{name}: missing top-level community link')
        pages['index.html'].require_links(community, guide, article)
        pages['news/index.html'].require_links(article)
        pages['community/index.html'].require_links(guide, game, article, BETA)
        pages['community/iphone-testers.html'].require_links(BETA, game, community, article,
                                                            prefix + 'privacy/offline-apps.html',
                                                            'mailto:xieqi@fiverays.ai')
        pages['projects/xieqi.html'].require_links(guide, community)
        pages['projects/slofox.html'].require_slofox_screenshots()
        if not (source / lang / 'projects/slofox.md').is_file():
            raise ValueError(f'{lang}: missing actual Slofox source translation')
        for asset in SLOFOX_SCREENS:
            if not (site / asset.lstrip('/')).is_file():
                raise ValueError(f'missing published screenshot {asset}')
        pages[ARTICLE].require_links(BETA, guide, game, community, prefix + 'news/')
        for name in ('community/index.html', 'community/iphone-testers.html', ARTICLE):
            if pages[name].links.count(BETA) != 1:
                raise ValueError(f'{lang}/{name}: expected exactly one TestFlight link')
            if not (source / lang / Path(name).with_suffix('.md')).is_file():
                raise ValueError(f'{lang}/{name}: missing actual source translation')
        # Compare both rendered listings with the actual dated articles, including
        # dates from future articles. Python's calendar provides an independent
        # check of the calendar formula in the Markdown templates.
        expected = []
        for path in (source / lang / 'news').glob('*/*/*.md'):
            rel = path.relative_to(source / lang).as_posix()
            if not re.fullmatch(r'news/\d{4}/\d{2}/\d{2}-.+\.md', rel):
                raise ValueError(f'not a dated news path: {path}')
            day = date.fromisoformat(rel[5:15].replace('/', '-'))
            headline = path.read_text(encoding='utf-8').splitlines()[0]
            if not headline.startswith('# '):
                raise ValueError(f'not a news headline: {path}')
            expected.append((prefix + rel[:-3] + '.html',
                             f'{weekdays.split()[day.weekday()]}, {day.isoformat()}',
                             headline[2:]))
        expected.sort(reverse=True)
        for name in ('index.html', 'news/index.html'):
            items = pages[name].items
            if len(items) != len(expected):
                raise ValueError(f'{lang}/{name}: wrong number of news entries')
            for item, (target, label, headline) in zip(items, expected):
                if (target not in item or not ''.join(item).startswith(label)
                        or ''.join(item[item.index(target) + 1:]) != headline):
                    raise ValueError(f'{lang}/{name}: bad headline, date, order or link for {target}')
    print(f'Verified YouTube and Instagram links, community, beta, Slofox screenshots and chronological news listings in all {len(WEEKDAYS)} languages.')


if __name__ == '__main__':
    try:
        verify(Path(sys.argv[1]), Path(sys.argv[2]))
    except (ValueError, KeyError, OSError) as exc:
        sys.exit(f'Invalid localized website content: {exc}')
