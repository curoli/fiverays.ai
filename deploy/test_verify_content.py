"""Regression tests for the rendered news and header-navigation parser."""
import importlib.util
from pathlib import Path
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location('verify_content', Path(__file__).with_name('verify-content.py'))
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class ContentParserTest(unittest.TestCase):
    def page(self, html):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'page.html'
            path.write_text(html, encoding='utf-8')
            return MODULE.Page(path)

    def test_homepage_only_dated_news_in_news_section(self):
        page = self.page('''<base href="/de/"><main>
          <h2>Other</h2><ul><li><a href="news/2024/01/01-other.html">Other</a></li></ul>
          <h2><a href="news/">Aktuelles</a></h2><ul>
          <li>Freitag, 2026-12-25 · <a href="news/2026/12/25-beta.html">Beta</a></li>
          <li><a href="about/">About</a></li></ul>
          <h2><a href="community/">Gemeinschaft</a></h2><ul><li>Not news</li></ul></main>''')
        self.assertEqual(len(page.items), 1)
        self.assertIn('/de/news/2026/12/25-beta.html', page.items[0])

    def test_archive_only_dated_article_links(self):
        page = self.page('''<base href="/de/news/"><main><h1>Aktuelles</h1><ul>
          <li>Dienstag, 2026-11-24 · <a href="2026/11/24-site.html">Website</a></li>
          <li><a href="../about/">About</a></li></ul></main>''')
        self.assertEqual(len(page.items), 1)
        self.assertEqual(page.items[0][-1], 'Website')

    def test_community_must_be_primary_header_navigation(self):
        page = self.page('''<base href="/de/"><header><nav class="primary-nav">
          <a data-label="community" href="community/">Gemeinschaft</a></nav></header>
          <main><a href="community/">Gemeinschaft</a></main>
          <footer><nav><a data-label="community" href="community/">Gemeinschaft</a></nav></footer>''')
        self.assertEqual(page.nav_links, ['/de/community/'])
        footer_only = self.page('''<base href="/de/"><header><nav class="primary-nav"></nav></header>
          <main></main><footer><nav><a data-label="community" href="community/">Gemeinschaft</a></nav></footer>''')
        self.assertEqual(footer_only.nav_links, [])
        secondary_only = self.page('''<base href="/de/"><header>
          <nav class="primary-nav"></nav><details class="languages"><nav>
          <a data-label="community" href="community/">Gemeinschaft</a></nav></details></header>''')
        self.assertEqual(secondary_only.nav_links, [])

    def test_social_links_from_primary_navigation_and_footer(self):
        links = {name: f'<a href="{url}">{name}</a>' for name, url in MODULE.SOCIAL_LINKS.items()}
        all_links = ''.join(links.values())
        header = '<header><nav class="primary-nav">' + all_links + '</nav></header>'
        footer = '<footer>' + all_links + '</footer>'
        self.page(header + footer).require_social_links()
        for name, link in links.items():
            url = MODULE.SOCIAL_LINKS[name]
            for bad in [
                header.replace(link, '') + footer,
                header + footer.replace(link, ''),
                header + footer.replace(url, 'https://example.com/'),
                header.replace(link, '') + '<header><nav class="secondary-nav">' + link + '</nav></header>' + footer,
                header + '<main>' + link + '</main>' + footer.replace(link, ''),
                header.replace(link, link * 2) + footer,
                header + footer.replace(link, link * 2),
            ]:
                with self.subTest(name=name, html=bad), self.assertRaises(ValueError):
                    self.page(bad).require_social_links()

    def test_slofox_requires_four_linked_images_with_alt_text(self):
        images = [f'<a href="{src}"><img src="{src}" alt="Screenshot {idx}"></a>'
                  for idx, src in enumerate(MODULE.SLOFOX_SCREENS)]
        def page(items):
            return self.page('<base href="/de/projects/slofox.html"><main>'
                             + ''.join(items) + '</main>')
        page(images).require_slofox_screenshots()
        for bad in [images[:-1], images + [images[0]], images[::-1],
                    [images[0].replace('alt="Screenshot 0"', 'alt=""')] + images[1:],
                    [images[0].replace('href="/assets/slofox/classic-talk.jpg"', 'href="/wrong.jpg"')] + images[1:]]:
            with self.assertRaises(ValueError):
                page(bad).require_slofox_screenshots()


if __name__ == '__main__':
    unittest.main()
