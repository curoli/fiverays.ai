# Five Rays AI

**Creamos herramientas para desarrolladores, juegos y aplicaciones experimentales.**

[Acerca de Five Rays AI](about/)

## [Proyectos](projects/)

Aquí tienes un recorrido rápido por nuestros proyectos.

Empieza por [Ryllis](projects/ryllis.html), el generador de sitios Markdown con el que hicimos esta web. Juega contra el ordenador en [Xieqi](projects/xieqi.html), compara borradores alternativos en [Rimbun](projects/rimbun.html) o provoca reacciones en cadena con [Spreat](projects/spreat.html) en el navegador.

[Mehrkat](projects/mehrkat.html) prepara informes de noticias bursátiles con fuentes. [Slofox](projects/slofox.html) ambienta conversaciones en un estudio virtual con dos presentadores animados. [TrayStack](projects/traystack.html) ayuda a buscar y revisar fragmentos de contratos.

## [Noticias](news/)

{# Dated articles use news/YYYY/MM/DD-slug.md; compute Gregorian weekday from the path (Zeller, Saturday = 0). #}
{% set headlines = {"news/2026/11/24-new-website.md": "Nuestro nuevo sitio web", "news/2026/12/25-xieqi-iphone-beta.md": "Xieqi: comienza la prueba en iPhone"} %}
{% set weekdays = ["sábado", "domingo", "lunes", "martes", "miércoles", "jueves", "viernes"] %}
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

## [Comunidad](community/)

Ya puedes probar la versión beta de Xieqi en iPhone. Estamos trabajando para que las pruebas en Android también sean posibles en los próximos días.

[Prueba Xieqi en iPhone](community/iphone-testers.html)
