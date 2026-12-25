# Five Rays AI

**আমরা ডেভেলপারদের জন্য টুল, গেম ও পরীক্ষামূলক অ্যাপ তৈরি করি।**

[Five Rays AI সম্পর্কে](about/)

## [প্রকল্প](projects/)

চলুন, আমাদের প্রকল্পগুলো একনজরে দেখে নিই।

শুরু করুন [Ryllis](projects/ryllis.html) দিয়ে, যে Markdown টুল দিয়ে এই সাইট বানানো হয়েছে। [Xieqi](projects/xieqi.html) খেলুন কম্পিউটারের বিরুদ্ধে, [Rimbun](projects/rimbun.html)-এ বিকল্প খসড়া তুলনা করুন বা ব্রাউজার গেম [Spreat](projects/spreat.html)-এ শৃঙ্খল বিক্রিয়া ঘটান।

[Mehrkat](projects/mehrkat.html) উৎসসহ শেয়ারবাজারের খবর সংক্ষেপে তুলে ধরে। [Slofox](projects/slofox.html) ভার্চুয়াল স্টুডিওতে দুই অ্যানিমেটেড উপস্থাপকের কথোপকথন সাজায়। [TrayStack](projects/traystack.html) চুক্তির অংশ খুঁজে পর্যালোচনা করতে সাহায্য করে।

## [সংবাদ](news/)

{# Dated articles use news/YYYY/MM/DD-slug.md; compute Gregorian weekday from the path (Zeller, Saturday = 0). #}
{% set headlines = {"news/2026/11/24-new-website.md": "আমাদের নতুন ওয়েবসাইট", "news/2026/12/25-xieqi-iphone-beta.md": "Xieqi: iPhone-এ পরীক্ষামূলক সংস্করণ চালু হয়েছে"} %}
{% set weekdays = ["শনিবার", "রবিবার", "সোমবার", "মঙ্গলবার", "বুধবার", "বৃহস্পতিবার", "শুক্রবার"] %}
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

## [কমিউনিটি](community/)

এখন iPhone-এ Xieqi-এর বেটা সংস্করণ পরীক্ষা করা যায়। আগামী কয়েক দিনের মধ্যে Android-এও পরীক্ষার সুযোগ দিতে আমরা কাজ করছি।

[iPhone-এ Xieqi পরীক্ষা করুন](community/iphone-testers.html)
