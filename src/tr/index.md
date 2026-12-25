# Five Rays AI

**Geliştirici araçları, oyunlar ve deneysel uygulamalar üretiyoruz.**

[Five Rays AI hakkında](about/)

## [Projeler](projects/)

Projelerimize kısaca göz atalım.

Bu siteyi oluşturduğumuz Markdown aracı [Ryllis](projects/ryllis.html) ile başlayın. [Xieqi](projects/xieqi.html) oyununda bilgisayara karşı oynayın, [Rimbun](projects/rimbun.html) ile farklı taslakları karşılaştırın veya tarayıcı oyunu [Spreat](projects/spreat.html) ile zincirleme tepkimeler başlatın.

[Mehrkat](projects/mehrkat.html) kaynaklarıyla birlikte borsa haberlerini özetler. [Slofox](projects/slofox.html) iki animasyonlu sunucuyla sanal stüdyoda sohbet canlandırır. [TrayStack](projects/traystack.html) sözleşmelerdeki bölümleri bulup incelemenize yardımcı olur.

## [Haberler](news/)

{# Dated articles use news/YYYY/MM/DD-slug.md; compute Gregorian weekday from the path (Zeller, Saturday = 0). #}
{% set headlines = {"news/2026/11/24-new-website.md": "Yeni web sitemiz", "news/2026/12/25-xieqi-iphone-beta.md": "Xieqi: iPhone testi başladı"} %}
{% set weekdays = ["Cumartesi", "Pazar", "Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma"] %}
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

## [Topluluk](community/)

Xieqi’nin iPhone beta sürümü artık test edilebilir. Android testini de önümüzdeki birkaç gün içinde başlatmak için çalışıyoruz.

[iPhone’da Xieqi’yi test et](community/iphone-testers.html)
