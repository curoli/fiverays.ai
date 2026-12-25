# Five Rays AI

**私たちは開発者向けツール、ゲーム、実験的なアプリケーションを作っています。**

[Five Rays AI について](about/)

## [プロジェクト](projects/)

主なプロジェクトをご紹介します。

まずは、このサイトに使っている Markdown サイトジェネレーター [Ryllis](projects/ryllis.html) をご覧ください。ボードゲーム [Xieqi](projects/xieqi.html) でコンピューターと対戦したり、[Rimbun](projects/rimbun.html) で草稿を比較したり、ブラウザーゲーム [Spreat](projects/spreat.html) で連鎖反応を起こしたりできます。

[Mehrkat](projects/mehrkat.html) は株式ニュースを出典付きでまとめます。[Slofox](projects/slofox.html) では、仮想スタジオで二人のアニメーション司会者が会話します。[TrayStack](projects/traystack.html) は契約書の該当箇所の検索と確認を支援します。

## [ニュース](news/)

{# Dated articles use news/YYYY/MM/DD-slug.md; compute Gregorian weekday from the path (Zeller, Saturday = 0). #}
{% set headlines = {"news/2026/11/24-new-website.md": "新しいウェブサイト", "news/2026/12/25-xieqi-iphone-beta.md": "Xieqi：iPhoneでのベータテストを開始しました"} %}
{% set weekdays = ["土曜日", "日曜日", "月曜日", "火曜日", "水曜日", "木曜日", "金曜日"] %}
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

## [コミュニティ](community/)

iPhoneでXieqiのベータ版をテストできるようになりました。数日中にAndroidでもテストできるよう準備を進めています。

[iPhoneでXieqiをテストする](community/iphone-testers.html)
