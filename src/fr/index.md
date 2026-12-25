# Five Rays AI

**Nous développons des outils pour les développeurs, des jeux et des applications expérimentales.**

[À propos de Five Rays AI](about/)

## [Projets](projects/)

Voici un aperçu de nos projets.

Découvrez [Ryllis](projects/ryllis.html), le générateur de sites Markdown utilisé ici. Affrontez l’ordinateur dans le jeu de société [Xieqi](projects/xieqi.html), comparez des variantes de texte dans [Rimbun](projects/rimbun.html) ou déclenchez des réactions en chaîne dans [Spreat](projects/spreat.html), un jeu sur navigateur.

[Mehrkat](projects/mehrkat.html) prépare des synthèses de l’actualité boursière avec leurs sources. [Slofox](projects/slofox.html) met en scène des conversations dans un studio virtuel avec deux animateurs. [TrayStack](projects/traystack.html) aide à retrouver et à examiner des passages de contrats.

## [Actualités](news/)

{# Dated articles use news/YYYY/MM/DD-slug.md; compute Gregorian weekday from the path (Zeller, Saturday = 0). #}
{% set headlines = {"news/2026/11/24-new-website.md": "Notre nouveau site", "news/2026/12/25-xieqi-iphone-beta.md": "Xieqi : les tests sur iPhone ont commencé"} %}
{% set weekdays = ["samedi", "dimanche", "lundi", "mardi", "mercredi", "jeudi", "vendredi"] %}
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

## [Communauté](community/)

Xieqi est maintenant disponible en version bêta sur iPhone. Nous travaillons pour permettre les tests sur Android dans les prochains jours.

[Tester Xieqi sur iPhone](community/iphone-testers.html)
