# Projects


{# Keep relevance scores aligned with the other language. Higher scores appear first. #}
{% set projects = [
    { "name": "Ryllis", "relevance": 70, "slug": "ryllis",
      "summary": "Ryllis builds multilingual static sites from Markdown and MiniJinja. It pairs translations by file path and can check links and report missing translations before you publish." },
    { "name": "Xieqi", "relevance": 60, "slug": "xieqi",
      "summary": "Xieqi (协棋) is a strategy board game in which pieces work together and support one another. It is also available as an app: play with another person on one device or practice against the computer." },
    { "name": "Rimbun", "relevance": 50, "slug": "rimbun",
      "summary": "Rimbun is an experimental platform for writing together. Readers can see a main version of a document and compare published alternatives section by section." },
    { "name": "Spreat", "relevance": 40, "slug": "spreat",
      "summary": "Spreat is a browser game prototype played on a hexagonal board. Players place atoms that can burst, spread to neighboring cells, and set off chain reactions." },
    { "name": "Mehrkat", "relevance": 30, "slug": "mehrkat",
      "summary": "Mehrkat creates AI-assisted briefings on stock news. Choose a company or ticker and a listing, then follow the citations to the sources behind the summary." },
    { "name": "Slofox", "relevance": 20, "slug": "slofox",
      "summary": "Slofox renders two animated talk-show hosts in a 3D studio. One responds to browser audio and the other to a microphone, so a conversation can be staged and recorded." },
    { "name": "TrayStack", "relevance": 10, "slug": "traystack",
      "summary": "TrayStack is a local prototype for storing and searching contracts. Search results point back to the passages they came from, so findings can be reviewed in context." },
] %}

{% for project in projects | sort(attribute="relevance", reverse=true) %}
## [{{ project.name }}![]({% if project.slug == "xieqi" %}/assets/xieqi/app-icon.svg{% elif project.slug == "ryllis" %}/assets/projects/ryllis.png{% else %}/assets/projects/{{ project.slug }}.svg{% endif %})]({{ project.slug }}.html)

{{ project.summary }}

{% endfor %}
