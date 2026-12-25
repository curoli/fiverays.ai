# Five Rays AI

**Kami membuat alat untuk pengembang, gim, dan aplikasi eksperimental.**

[Tentang Five Rays AI](about/)

## [Proyek](projects/)

Mari lihat sekilas proyek kami.

Mulailah dengan [Ryllis](projects/ryllis.html), generator situs Markdown yang kami gunakan di sini. Lawan komputer di [Xieqi](projects/xieqi.html), bandingkan draf di [Rimbun](projects/rimbun.html), atau ciptakan reaksi berantai di gim peramban [Spreat](projects/spreat.html).

[Mehrkat](projects/mehrkat.html) merangkum berita saham beserta sumbernya. [Slofox](projects/slofox.html) menampilkan percakapan di studio virtual dengan dua pembawa acara animasi. [TrayStack](projects/traystack.html) membantu mencari dan meninjau kutipan kontrak.

## [Berita](news/)

{# Dated articles use news/YYYY/MM/DD-slug.md; compute Gregorian weekday from the path (Zeller, Saturday = 0). #}
{% set headlines = {"news/2026/11/24-new-website.md": "Situs web baru kami", "news/2026/12/25-xieqi-iphone-beta.md": "Xieqi: uji coba di iPhone telah dimulai"} %}
{% set weekdays = ["Sabtu", "Minggu", "Senin", "Selasa", "Rabu", "Kamis", "Jumat"] %}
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

## [Komunitas](community/)

Xieqi kini dapat diuji coba dalam versi beta di iPhone. Kami sedang mengupayakan agar uji coba Android juga tersedia dalam beberapa hari mendatang.

[Uji coba Xieqi di iPhone](community/iphone-testers.html)
