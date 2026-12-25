# Five Rays AI

**ہم ڈویلپرز کے لیے ٹولز، گیمز اور تجرباتی ایپس بناتے ہیں۔**

[Five Rays AI کے بارے میں](about/)

## [منصوبے](projects/)

آئیے اپنے منصوبوں پر ایک نظر ڈالیں۔

[Ryllis](projects/ryllis.html) سے شروع کریں، یہ وہ Markdown ٹول ہے جس سے یہ ویب سائٹ بنی ہے۔ [Xieqi](projects/xieqi.html) میں کمپیوٹر کے خلاف کھیلیں، [Rimbun](projects/rimbun.html) میں متبادل مسودوں کا موازنہ کریں یا براؤزر گیم [Spreat](projects/spreat.html) میں سلسلہ وار ردعمل شروع کریں۔

[Mehrkat](projects/mehrkat.html) حصص کی خبروں کا خلاصہ حوالوں کے ساتھ پیش کرتا ہے۔ [Slofox](projects/slofox.html) ورچوئل اسٹوڈیو میں دو متحرک میزبانوں کی گفتگو پیش کرتا ہے۔ [TrayStack](projects/traystack.html) معاہدوں کے اقتباسات ڈھونڈنے اور جانچنے میں مدد کرتا ہے۔

## [خبریں](news/)

{# Dated articles use news/YYYY/MM/DD-slug.md; compute Gregorian weekday from the path (Zeller, Saturday = 0). #}
{% set headlines = {"news/2026/11/24-new-website.md": "ہماری نئی ویب سائٹ", "news/2026/12/25-xieqi-iphone-beta.md": "Xieqi: iPhone پر آزمائش شروع ہو گئی"} %}
{% set weekdays = ["ہفتہ", "اتوار", "پیر", "منگل", "بدھ", "جمعرات", "جمعہ"] %}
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

## [کمیونٹی](community/)

اب iPhone پر Xieqi کا بیٹا ورژن آزمایا جا سکتا ہے۔ ہم اگلے چند دنوں میں Android پر بھی آزمائش کی سہولت فراہم کرنے کے لیے کام کر رہے ہیں۔

[iPhone پر Xieqi آزمائیں](community/iphone-testers.html)
