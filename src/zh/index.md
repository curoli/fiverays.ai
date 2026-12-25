# Five Rays AI

**我们开发面向开发者的工具、游戏和实验性应用。**

[关于 Five Rays AI](about/)

## [项目](projects/)

快速了解我们的项目。

先来看看 [Ryllis](projects/ryllis.html)，本网站就是用这款 Markdown 网站生成器制作的。你可以在棋类游戏 [Xieqi](projects/xieqi.html) 中与电脑对弈，在 [Rimbun](projects/rimbun.html) 中比较不同草稿，或在网页游戏 [Spreat](projects/spreat.html) 中触发连锁反应。

[Mehrkat](projects/mehrkat.html) 汇总股票新闻并附上来源。[Slofox](projects/slofox.html) 让两位动画主持人在虚拟演播室中对话。[TrayStack](projects/traystack.html) 帮助你查找和审阅合同段落。

## [新闻](news/)

{# Dated articles use news/YYYY/MM/DD-slug.md; compute Gregorian weekday from the path (Zeller, Saturday = 0). #}
{% set headlines = {"news/2026/11/24-new-website.md": "我们的新网站", "news/2026/12/25-xieqi-iphone-beta.md": "协棋（Xieqi）iPhone 测试现已开始"} %}
{% set weekdays = ["星期六", "星期日", "星期一", "星期二", "星期三", "星期四", "星期五"] %}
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

## [社区](community/)

现在可以在 iPhone 上体验 Xieqi 的测试版。我们正在努力争取在未来几天内开放 Android 测试。

[在 iPhone 上测试 Xieqi](community/iphone-testers.html)
