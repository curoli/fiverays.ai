# Five Rays AI

**We’re a software factory building developer tools, games, and experimental applications.**

[About Five Rays AI](about/)

## [Projects](projects/)

Here’s a quick tour of our projects.

Start with [Ryllis](projects/ryllis.html), the Markdown site builder behind this website. You can play the board game [Xieqi](projects/xieqi.html) against the computer, compare alternative drafts in [Rimbun](projects/rimbun.html), or trigger chain reactions in the browser game [Spreat](projects/spreat.html).

[Mehrkat](projects/mehrkat.html) puts together stock-news briefings with sources. [Slofox](projects/slofox.html) stages conversations in a virtual studio with two animated hosts, and [TrayStack](projects/traystack.html) helps you find and review passages in contracts.

## [News](news/)

{# Dated articles use news/YYYY/MM/DD-slug.md; compute Gregorian weekday from the path (Zeller, Saturday = 0). #}
{% set headlines = {"news/2026/11/24-new-website.md": "Our new website", "news/2026/12/25-xieqi-iphone-beta.md": "Xieqi: iPhone beta testing has begun"} %}
{% set weekdays = ["Saturday", "Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday"] %}
{% for article in pages | sort(attribute="path", reverse=true) if article.path[:5] == "news/" and article.path[9:10] == "/" and article.path[12:13] == "/" %}
{% set filename = article.path[13:] -%}
{% set date = article.path[5:15] | replace("/", "-") -%}
{% set year = article.path[5:9] | int -%}
{% set month = article.path[10:12] | int -%}
{% set day = article.path[13:15] | int -%}
{% if month < 3 %}{% set year = year - 1 %}{% set month = month + 12 %}{% endif -%}
{% set weekday = (day + (13 * (month + 1)) // 5 + year + year // 4 - year // 100 + year // 400) % 7 -%}
- {{ weekdays[weekday] }}, {{ date }} · [{{ headlines[article.path] | default(filename[3:-3] | replace("-", " ") | capitalize) }}]({{ article.url }})
{%- endfor %}

## [Community](community/)

Xieqi is now available for beta testing on iPhone. We are working to make Android testing available in the next few days.

[Test Xieqi on iPhone](community/iphone-testers.html)
