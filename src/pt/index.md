# Five Rays AI

**Criamos ferramentas para programadores, jogos e aplicações experimentais.**

[Sobre a Five Rays AI](about/)

## [Projetos](projects/)

Eis uma breve visita guiada pelos nossos projetos.

Comece pelo [Ryllis](projects/ryllis.html), o gerador de sítios em Markdown que usamos aqui. Jogue [Xieqi](projects/xieqi.html) contra o computador, compare rascunhos no [Rimbun](projects/rimbun.html) ou provoque reações em cadeia no jogo de navegador [Spreat](projects/spreat.html).

O [Mehrkat](projects/mehrkat.html) reúne notícias da bolsa com as respetivas fontes. O [Slofox](projects/slofox.html) encena conversas num estúdio virtual com dois apresentadores animados. O [TrayStack](projects/traystack.html) ajuda a encontrar e rever excertos de contratos.

## [Notícias](news/)

{# Dated articles use news/YYYY/MM/DD-slug.md; compute Gregorian weekday from the path (Zeller, Saturday = 0). #}
{% set headlines = {"news/2026/11/24-new-website.md": "O nosso novo sítio", "news/2026/12/25-xieqi-iphone-beta.md": "Xieqi: começaram os testes no iPhone"} %}
{% set weekdays = ["sábado", "domingo", "segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira"] %}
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

## [Comunidade](community/)

Já podes testar a versão beta de Xieqi no iPhone. Estamos a trabalhar para disponibilizar os testes no Android nos próximos dias.

[Testar Xieqi no iPhone](community/iphone-testers.html)
