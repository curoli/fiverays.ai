# Проекты

{% set projects = [
  {
    "name": "Ryllis",
    "relevance": 70,
    "slug": "ryllis",
    "summary": "Генератор многоязычных статических сайтов из Markdown и MiniJinja с проверкой ссылок и переводов."
  },
  {
    "name": "Xieqi",
    "relevance": 60,
    "slug": "xieqi",
    "summary": "Xieqi (协棋) — стратегическая настольная игра, в которой фигуры взаимодействуют и поддерживают друг друга. Она также доступна в виде приложения: можно играть вдвоём на одном устройстве или тренироваться против компьютера."
  },
  {
    "name": "Rimbun",
    "relevance": 50,
    "slug": "rimbun",
    "summary": "Экспериментальная платформа для совместной работы над текстом и сравнения версий разделов."
  },
  {
    "name": "Spreat",
    "relevance": 40,
    "slug": "spreat",
    "summary": "Браузерная игра, где атомы взрываются на шестиугольном поле и вызывают цепные реакции."
  },
  {
    "name": "Mehrkat",
    "relevance": 30,
    "slug": "mehrkat",
    "summary": "Обзоры биржевых новостей с помощью ИИ и ссылками на источники."
  },
  {
    "name": "Slofox",
    "relevance": 20,
    "slug": "slofox",
    "summary": "Два анимированных ведущих реагируют на звук браузера и микрофона в 3D-студии."
  },
  {
    "name": "TrayStack",
    "relevance": 10,
    "slug": "traystack",
    "summary": "Локальный прототип для поиска и проверки фрагментов договоров в контексте."
  }
] %}

{% for project in projects | sort(attribute="relevance", reverse=true) %}
## [{{ project.name }}![]({% if project.slug == "xieqi" %}/assets/xieqi/app-icon.svg{% elif project.slug == "ryllis" %}/assets/projects/ryllis.png{% else %}/assets/projects/{{ project.slug }}.svg{% endif %})]({{ project.slug }}.html)

{{ project.summary }}

{% endfor %}
