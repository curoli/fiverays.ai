# Proyectos

{% set projects = [
  {
    "name": "Ryllis",
    "relevance": 70,
    "slug": "ryllis",
    "summary": "Generador de sitios estáticos multilingües con Markdown y MiniJinja que comprueba enlaces y traducciones."
  },
  {
    "name": "Xieqi",
    "relevance": 60,
    "slug": "xieqi",
    "summary": "Xieqi (协棋) es un juego de mesa de estrategia en el que las piezas colaboran y se apoyan entre sí. También existe como aplicación: juega con otra persona en el mismo dispositivo o practica contra el ordenador."
  },
  {
    "name": "Rimbun",
    "relevance": 50,
    "slug": "rimbun",
    "summary": "Plataforma experimental de escritura colaborativa con alternativas publicadas por sección."
  },
  {
    "name": "Spreat",
    "relevance": 40,
    "slug": "spreat",
    "summary": "Juego de navegador en un tablero hexagonal donde los átomos estallan en cadena."
  },
  {
    "name": "Mehrkat",
    "relevance": 30,
    "slug": "mehrkat",
    "summary": "Informes de noticias bursátiles asistidos por IA, con citas para consultar las fuentes."
  },
  {
    "name": "Slofox",
    "relevance": 20,
    "slug": "slofox",
    "summary": "Dos presentadores animados reaccionan al navegador y al micrófono en un estudio 3D."
  },
  {
    "name": "TrayStack",
    "relevance": 10,
    "slug": "traystack",
    "summary": "Prototipo local para encontrar y revisar pasajes de contratos en contexto."
  }
] %}

{% for project in projects | sort(attribute="relevance", reverse=true) %}
## [{{ project.name }}![]({% if project.slug == "xieqi" %}/assets/xieqi/app-icon.svg{% elif project.slug == "ryllis" %}/assets/projects/ryllis.png{% else %}/assets/projects/{{ project.slug }}.svg{% endif %})]({{ project.slug }}.html)

{{ project.summary }}

{% endfor %}
