# منصوبے

{% set projects = [
  {
    "name": "Ryllis",
    "relevance": 70,
    "slug": "ryllis",
    "summary": "Markdown اور MiniJinja سے کثیر لسانی اسٹیٹک سائٹس اور لنکس اور تراجم کی جانچ۔"
  },
  {
    "name": "Xieqi",
    "relevance": 60,
    "slug": "xieqi",
    "summary": "Xieqi (协棋) ایک حکمتِ عملی کا بورڈ گیم ہے جس میں مہرے مل کر کام کرتے ہیں اور ایک دوسرے کی مدد کرتے ہیں۔ یہ ایپ کے طور پر بھی دستیاب ہے: ایک ہی ڈیوائس پر دو افراد کھیل سکتے ہیں یا کمپیوٹر کے خلاف مشق کر سکتے ہیں۔"
  },
  {
    "name": "Rimbun",
    "relevance": 50,
    "slug": "rimbun",
    "summary": "مل کر لکھنے اور شائع شدہ متبادل حصوں کا موازنہ کرنے کا تجرباتی پلیٹ فارم۔"
  },
  {
    "name": "Spreat",
    "relevance": 40,
    "slug": "spreat",
    "summary": "مسدسی بورڈ پر ایٹموں کے سلسلہ وار دھماکوں والی براؤزر گیم۔"
  },
  {
    "name": "Mehrkat",
    "relevance": 30,
    "slug": "mehrkat",
    "summary": "مصنوعی ذہانت کی مدد سے حصص کی خبروں کے خلاصے، اصل حوالوں کے ساتھ۔"
  },
  {
    "name": "Slofox",
    "relevance": 20,
    "slug": "slofox",
    "summary": "تھری ڈی اسٹوڈیو میں دو میزبان براؤزر اور مائیکروفون کی آڈیو پر ردعمل دیتے ہیں۔"
  },
  {
    "name": "TrayStack",
    "relevance": 10,
    "slug": "traystack",
    "summary": "معاہدوں کے اقتباسات تلاش اور سیاق میں جانچنے کا مقامی پروٹوٹائپ۔"
  }
] %}

{% for project in projects | sort(attribute="relevance", reverse=true) %}
## [{{ project.name }}![]({% if project.slug == "xieqi" %}/assets/xieqi/app-icon.svg{% elif project.slug == "ryllis" %}/assets/projects/ryllis.png{% else %}/assets/projects/{{ project.slug }}.svg{% endif %})]({{ project.slug }}.html)

{{ project.summary }}

{% endfor %}
