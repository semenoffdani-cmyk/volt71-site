import re
from pathlib import Path

ROOT = Path(__file__).parent

# ========== 1. ГЛАВНАЯ ==========
index_path = ROOT / "index.html"
content = index_path.read_text(encoding="utf-8")

# title
content = content.replace(
    "<title>Электромонтаж в Туле и области для домов и бизнеса — ВОЛЬТ71</title>",
    "<title>Электрик в Туле и области — электромонтаж для домов и бизнеса — ВОЛЬТ71</title>",
)

# h1
content = content.replace(
    "<h1>Электромонтаж в Туле и Тульской области для домов, складов и бизнеса</h1>",
    "<h1>Электрик в Туле и Тульской области — электромонтаж для домов, складов и бизнеса</h1>",
)

# hero-абзац
content = content.replace(
    "Профессиональный электромонтаж для частных домов,",
    "Вызов электрика на дом и профессиональный электромонтаж для частных домов,",
)

# FAQ — добавляем 3 вопроса перед закрывающим </div> блока faq
faq_addition = """
    <details>
      <summary>Сколько стоит вызов электрика в Туле?</summary>
      <p>Стоимость зависит от задачи: выезд, диагностика и объём работ. Предварительная оценка — после обсуждения задачи.</p>
    </details>
    <details>
      <summary>Можно ли вызвать электрика на дом?</summary>
      <p>Да. Выезжаем в Тулу, Щёкино, Советск и Тульскую область. Можно вызвать мастера на дом или на объект.</p>
    </details>
    <details>
      <summary>Работаете ли вы в Щёкино и Советске?</summary>
      <p>Да. Работаем в Туле, Щёкино, Советске и Тульской области. Выезд за пределы обсуждается отдельно.</p>
    </details>
"""

faq_anchor = "</details>\n  </div>\n</section>\n<section class=\"contact\" id=\"contact\">"
if faq_anchor in content:
    content = content.replace(
        faq_anchor,
        "</details>\n" + faq_addition + "  </div>\n</section>\n<section class=\"contact\" id=\"contact\">",
    )
else:
    print("WARN: FAQ anchor not found on index.html")

index_path.write_text(content, encoding="utf-8")
print("OK: index.html updated")

# ========== 2. СТРАНИЦЫ УСЛУГ ==========
services = {
    "wiring": {
        "title_old": "<title>Монтаж электропроводки и кабельных линий в Туле — ВОЛЬТ71</title>",
        "title_new": "<title>Электропроводка и замена проводки в Туле — ВОЛЬТ71</title>",
        "hero_old": "Выполняем монтаж электропроводки и прокладку кабельных линий",
        "hero_new": "Выполняем замену проводки и монтаж электропроводки, прокладку кабельных линий",
    },
    "electrical-panels": {
        "title_old": "<title>Сборка и монтаж электрощитов в Туле — ВОЛЬТ71</title>",
        "title_new": "<title>Электрощит и сборка электрощитов в Туле — ВОЛЬТ71</title>",
        "hero_old": "Выполняем сборку, монтаж и модернизацию электрических щитов",
        "hero_new": "Выполняем сборку электрощита, монтаж и модернизацию электрических щитов",
    },
    "lighting": {
        "title_old": "<title>Монтаж и подключение освещения в Туле — ВОЛЬТ71</title>",
        "title_new": "<title>Освещение в Туле — монтаж и подключение — ВОЛЬТ71</title>",
        "hero_old": "Монтаж и подключение внутреннего и наружного освещения",
        "hero_new": "Монтаж и подключение освещения: уличное освещение, свет в доме и на объекте",
    },
    "house-electrical": {
        "title_old": None,
        "title_new": None,
        "hero_old": "Выполняем электромонтаж в частных домах в Туле и Тульской области:",
        "hero_new": "Вызывайте электрика в Туле, Щёкино, Советске и области. Выполняем электромонтаж в частных домах:",
    },
    "warehouse-electrical": {
        "title_old": None,
        "title_new": None,
        "hero_old": "Электромонтаж для складских помещений —",
        "hero_new": "Электромонтаж складов в Туле, Щёкино, Советске и области —",
    },
    "commercial-electrical": {
        "title_old": None,
        "title_new": None,
        "hero_old": "Электромонтаж для магазинов, офисов, торговых, складских и других",
        "hero_new": "Электромонтаж коммерческих помещений в Туле, Щёкино, Советске для магазинов, офисов, торговых, складских и других",
    },
}

for slug, m in services.items():
    file = ROOT / "services" / slug / "index.html"
    if not file.exists():
        print(f"SKIP: {file} not found")
        continue
    c = file.read_text(encoding="utf-8")
    if m["title_old"]:
        c = c.replace(m["title_old"], m["title_new"])
    c = c.replace(m["hero_old"], m["hero_new"])
    file.write_text(c, encoding="utf-8")
    print(f"OK: {slug} updated")

print("\nГотово. Проверьте git diff.")