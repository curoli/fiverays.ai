# المشاريع

{% set projects = [
  {
    "name": "Ryllis",
    "relevance": 70,
    "slug": "ryllis",
    "summary": "مولّد مواقع ثابتة متعددة اللغات من Markdown وMiniJinja مع فحص الروابط والترجمات."
  },
  {
    "name": "Xieqi",
    "relevance": 60,
    "slug": "xieqi",
    "summary": "Xieqi (协棋) لعبة لوحية استراتيجية تتعاون فيها القطع وتدعم بعضها بعضًا. وهي متوفرة أيضًا كتطبيق: يمكنك اللعب مع شخص آخر على الجهاز نفسه أو التدرب أمام الحاسوب."
  },
  {
    "name": "Rimbun",
    "relevance": 50,
    "slug": "rimbun",
    "summary": "منصّة تجريبية للكتابة المشتركة ومقارنة النسخ المنشورة لكل قسم."
  },
  {
    "name": "Spreat",
    "relevance": 40,
    "slug": "spreat",
    "summary": "لعبة متصفح تنفجر فيها الذرات على لوحة سداسية لتطلق تفاعلات متسلسلة."
  },
  {
    "name": "Mehrkat",
    "relevance": 30,
    "slug": "mehrkat",
    "summary": "موجزات لأخبار الأسهم بمساعدة الذكاء الاصطناعي مع إحالات إلى المصادر."
  },
  {
    "name": "Slofox",
    "relevance": 20,
    "slug": "slofox",
    "summary": "مقدّمان متحركان يستجيبان لصوت المتصفح والميكروفون في استوديو ثلاثي الأبعاد."
  },
  {
    "name": "TrayStack",
    "relevance": 10,
    "slug": "traystack",
    "summary": "نموذج محلي للبحث عن مقاطع العقود ومراجعتها في سياقها."
  }
] %}

{% for project in projects | sort(attribute="relevance", reverse=true) %}
## [{{ project.name }}![]({% if project.slug == "xieqi" %}/assets/xieqi/app-icon.svg{% elif project.slug == "ryllis" %}/assets/projects/ryllis.png{% else %}/assets/projects/{{ project.slug }}.svg{% endif %})]({{ project.slug }}.html)

{{ project.summary }}

{% endfor %}
