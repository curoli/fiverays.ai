# Projetos

{% set projects = [
  {
    "name": "Ryllis",
    "relevance": 70,
    "slug": "ryllis",
    "summary": "Gerador de sítios estáticos multilingues com Markdown e MiniJinja e verificação de ligações e traduções."
  },
  {
    "name": "Xieqi",
    "relevance": 60,
    "slug": "xieqi",
    "summary": "Xieqi (协棋) é um jogo de tabuleiro de estratégia em que as peças cooperam e se apoiam mutuamente. Também existe como aplicação: joga com outra pessoa no mesmo dispositivo ou pratica contra o computador."
  },
  {
    "name": "Rimbun",
    "relevance": 50,
    "slug": "rimbun",
    "summary": "Plataforma experimental para escrever em conjunto e comparar versões publicadas por secção."
  },
  {
    "name": "Spreat",
    "relevance": 40,
    "slug": "spreat",
    "summary": "Jogo de navegador em que átomos rebentam e desencadeiam reações em cadeia num tabuleiro hexagonal."
  },
  {
    "name": "Mehrkat",
    "relevance": 30,
    "slug": "mehrkat",
    "summary": "Resumos de notícias da bolsa com assistência de IA e ligações para as fontes."
  },
  {
    "name": "Slofox",
    "relevance": 20,
    "slug": "slofox",
    "summary": "Dois apresentadores animados num estúdio 3D reagem ao som do navegador e do microfone."
  },
  {
    "name": "TrayStack",
    "relevance": 10,
    "slug": "traystack",
    "summary": "Protótipo local para pesquisar e rever excertos de contratos em contexto."
  }
] %}

{% for project in projects | sort(attribute="relevance", reverse=true) %}
## [{{ project.name }}![]({% if project.slug == "xieqi" %}/assets/xieqi/app-icon.svg{% elif project.slug == "ryllis" %}/assets/projects/ryllis.png{% else %}/assets/projects/{{ project.slug }}.svg{% endif %})]({{ project.slug }}.html)

{{ project.summary }}

{% endfor %}
