# परियोजनाएँ

{% set projects = [
  {
    "name": "Ryllis",
    "relevance": 70,
    "slug": "ryllis",
    "summary": "Markdown और MiniJinja से बहुभाषी साइट बनाता है और लिंक व अनुवाद जाँचता है।"
  },
  {
    "name": "Xieqi",
    "relevance": 60,
    "slug": "xieqi",
    "summary": "Xieqi (协棋) एक रणनीतिक बोर्ड गेम है जिसमें मोहरे मिलकर काम करते हैं और एक-दूसरे का समर्थन करते हैं। यह ऐप के रूप में भी उपलब्ध है: एक ही डिवाइस पर दो लोग खेल सकते हैं या अकेले कंप्यूटर के विरुद्ध अभ्यास कर सकते हैं।"
  },
  {
    "name": "Rimbun",
    "relevance": 50,
    "slug": "rimbun",
    "summary": "सहयोगी लेखन और प्रकाशित खंडों की तुलना के लिए प्रयोगात्मक मंच।"
  },
  {
    "name": "Spreat",
    "relevance": 40,
    "slug": "spreat",
    "summary": "षट्भुज बोर्ड पर परमाणुओं के विस्फोट की श्रृंखला वाला ब्राउज़र गेम।"
  },
  {
    "name": "Mehrkat",
    "relevance": 30,
    "slug": "mehrkat",
    "summary": "स्रोतों के साथ शेयर समाचारों का AI-सहायित सार।"
  },
  {
    "name": "Slofox",
    "relevance": 20,
    "slug": "slofox",
    "summary": "3D स्टूडियो में ब्राउज़र और माइक्रोफ़ोन की ध्वनि पर प्रतिक्रिया देने वाले दो प्रस्तुतकर्ता।"
  },
  {
    "name": "TrayStack",
    "relevance": 10,
    "slug": "traystack",
    "summary": "अनुबंधों में अंश खोजने और संदर्भ सहित जाँचने का स्थानीय प्रोटोटाइप।"
  }
] %}

{% for project in projects | sort(attribute="relevance", reverse=true) %}
## [{{ project.name }}![]({% if project.slug == "xieqi" %}/assets/xieqi/app-icon.svg{% elif project.slug == "ryllis" %}/assets/projects/ryllis.png{% else %}/assets/projects/{{ project.slug }}.svg{% endif %})]({{ project.slug }}.html)

{{ project.summary }}

{% endfor %}
