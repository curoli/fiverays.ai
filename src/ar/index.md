# Five Rays AI

**نطوّر أدوات للمبرمجين وألعابًا وتطبيقات تجريبية.**

[عن Five Rays AI](about/)

## [المشاريع](projects/)

إليكم جولة سريعة في مشاريعنا.

ابدؤوا مع [Ryllis](projects/ryllis.html)، أداة إنشاء مواقع Markdown التي بنينا بها هذا الموقع. يمكنكم اللعب ضد الحاسوب في [Xieqi](projects/xieqi.html)، أو مقارنة مسودات بديلة في [Rimbun](projects/rimbun.html)، أو إطلاق تفاعلات متسلسلة في لعبة المتصفح [Spreat](projects/spreat.html).

يقدّم [Mehrkat](projects/mehrkat.html) ملخصات لأخبار الأسهم مع مصادرها. ويعرض [Slofox](projects/slofox.html) محادثات في استوديو افتراضي مع مقدّمَين متحركَين. ويساعد [TrayStack](projects/traystack.html) في البحث عن مقاطع من العقود ومراجعتها.

## [الأخبار](news/)

{# Dated articles use news/YYYY/MM/DD-slug.md; compute Gregorian weekday from the path (Zeller, Saturday = 0). #}
{% set headlines = {"news/2026/11/24-new-website.md": "موقعنا الجديد", "news/2026/12/25-xieqi-iphone-beta.md": "Xieqi: بدأ الاختبار على iPhone"} %}
{% set weekdays = ["السبت", "الأحد", "الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة"] %}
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

## [المجتمع](community/)

يمكن الآن تجربة النسخة التجريبية من Xieqi على iPhone. نعمل على إتاحة الاختبار على Android أيضًا خلال الأيام القليلة المقبلة.

[جرّب Xieqi على iPhone](community/iphone-testers.html)
