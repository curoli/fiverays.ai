# Five Rays AI

**हम डेवलपर टूल, गेम और प्रयोगात्मक ऐप बनाते हैं।**

[Five Rays AI के बारे में](about/)

## [परियोजनाएँ](projects/)

आइए हमारी परियोजनाओं पर एक नज़र डालें।

शुरू करें [Ryllis](projects/ryllis.html) से, जिस Markdown साइट जनरेटर से यह वेबसाइट बनी है। [Xieqi](projects/xieqi.html) में कंप्यूटर के विरुद्ध खेलें, [Rimbun](projects/rimbun.html) में वैकल्पिक मसौदों की तुलना करें या ब्राउज़र गेम [Spreat](projects/spreat.html) में श्रृंखला प्रतिक्रियाएँ शुरू करें।

[Mehrkat](projects/mehrkat.html) स्रोतों के साथ शेयर बाज़ार की ख़बरों का सार देता है। [Slofox](projects/slofox.html) आभासी स्टूडियो में दो एनिमेटेड प्रस्तुतकर्ताओं की बातचीत दिखाता है। [TrayStack](projects/traystack.html) अनुबंधों के अंश खोजने और उनकी समीक्षा करने में मदद करता है।

## [समाचार](news/)

{# Dated articles use news/YYYY/MM/DD-slug.md; compute Gregorian weekday from the path (Zeller, Saturday = 0). #}
{% set headlines = {"news/2026/11/24-new-website.md": "हमारी नई वेबसाइट", "news/2026/12/25-xieqi-iphone-beta.md": "Xieqi: iPhone पर परीक्षण शुरू हुआ"} %}
{% set weekdays = ["शनिवार", "रविवार", "सोमवार", "मंगलवार", "बुधवार", "गुरुवार", "शुक्रवार"] %}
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

## [समुदाय](community/)

अब iPhone पर Xieqi के बीटा संस्करण का परीक्षण किया जा सकता है। हम अगले कुछ दिनों में Android पर भी परीक्षण उपलब्ध कराने के लिए काम कर रहे हैं।

[iPhone पर Xieqi आज़माएँ](community/iphone-testers.html)
