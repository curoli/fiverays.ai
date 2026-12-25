# Five Rays AI

**Мы создаём инструменты для разработчиков, игры и экспериментальные приложения.**

[О Five Rays AI](about/)

## [Проекты](projects/)

Коротко познакомимся с нашими проектами.

Начните с [Ryllis](projects/ryllis.html), генератора сайтов на Markdown, с помощью которого создан этот сайт. Сыграйте с компьютером в [Xieqi](projects/xieqi.html), сравните черновики в [Rimbun](projects/rimbun.html) или запустите цепную реакцию в браузерной игре [Spreat](projects/spreat.html).

[Mehrkat](projects/mehrkat.html) готовит обзоры биржевых новостей со ссылками на источники. [Slofox](projects/slofox.html) ставит беседы в виртуальной студии с двумя анимированными ведущими. [TrayStack](projects/traystack.html) помогает искать и проверять фрагменты договоров.

## [Новости](news/)

{# Dated articles use news/YYYY/MM/DD-slug.md; compute Gregorian weekday from the path (Zeller, Saturday = 0). #}
{% set headlines = {"news/2026/11/24-new-website.md": "Наш новый сайт", "news/2026/12/25-xieqi-iphone-beta.md": "Xieqi: началось тестирование на iPhone"} %}
{% set weekdays = ["суббота", "воскресенье", "понедельник", "вторник", "среда", "четверг", "пятница"] %}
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

## [Сообщество](community/)

Бета-версия Xieqi уже доступна для тестирования на iPhone. Мы работаем над тем, чтобы в ближайшие дни открыть тестирование и на Android.

[Тестирование Xieqi на iPhone](community/iphone-testers.html)
