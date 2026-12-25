# Five Rays AI

**Wir sind eine Softwarefabrik und entwickeln Werkzeuge für Entwickler, Spiele und experimentelle Anwendungen.**

[Über Five Rays AI](about/)

## [Projekte](projects/)

Hier ist ein kurzer Rundgang durch unsere Projekte.

Den Anfang macht [Ryllis](projects/ryllis.html), der Markdown-Generator hinter dieser Website. Du kannst im Brettspiel [Xieqi](projects/xieqi.html) gegen den Computer antreten, in [Rimbun](projects/rimbun.html) alternative Textfassungen vergleichen oder im Browserspiel [Spreat](projects/spreat.html) Kettenreaktionen auslösen.

[Mehrkat](projects/mehrkat.html) erstellt Zusammenfassungen von Börsennachrichten mit Quellenangaben. [Slofox](projects/slofox.html) inszeniert Gespräche in einem virtuellen Studio mit zwei animierten Moderatoren, und [TrayStack](projects/traystack.html) hilft beim Auffinden und Prüfen von Vertragsstellen.

## [Aktuelles](news/)

{# Dated articles use news/YYYY/MM/DD-slug.md; compute Gregorian weekday from the path (Zeller, Saturday = 0). #}
{% set headlines = {"news/2026/11/24-new-website.md": "Unsere neue Website", "news/2026/12/25-xieqi-iphone-beta.md": "Xieqi: Der iPhone-Test hat begonnen"} %}
{% set weekdays = ["Samstag", "Sonntag", "Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag"] %}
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

## [Gemeinschaft](community/)

Die Beta-Version von Xieqi kann jetzt auf dem iPhone getestet werden. Wir arbeiten daran, dass der Test auch auf Android in den nächsten Tagen möglich wird.

[Xieqi auf dem iPhone testen](community/iphone-testers.html)
