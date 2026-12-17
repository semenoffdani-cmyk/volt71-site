#!/usr/bin/env python3
"""
ВОЛЬТ71 — добавление блока «Цены» на 11 страниц услуг.
Запускать из корня репозитория volt71-site-clone:
    python add_prices.py
"""
from pathlib import Path
from datetime import datetime
from html import escape
import shutil
import sys

ROOT = Path.cwd()
RUN_ID = datetime.now().strftime("%Y%m%d-%H%M%S")

# === ЦЕНЫ ПО РЫНКУ ТУЛЫ (ориентировочные «от») ===
# Поправьте под свои реальные расценки, если нужно.
PRICES = {
    "house-electrical": [
        ("Прокладка кабеля (3-жильный, до 4 мм²)", "от 160 ₽/пог. м"),
        ("Сборка электрощита до 12 модулей", "от 6 000 ₽"),
        ("Установка розетки/выключателя", "от 400 ₽/шт"),
        ("Монтаж светильника", "от 500 ₽/шт"),
    ],
    "warehouse-electrical": [
        ("Прокладка силового кабеля", "от 200 ₽/пог. м"),
        ("Монтаж освещения (точка)", "от 700 ₽/шт"),
        ("Сборка распределительного щита", "от 8 000 ₽"),
        ("Подключение оборудования", "от 1 500 ₽"),
    ],
    "commercial-electrical": [
        ("Монтаж кабельных линий", "от 200 ₽/пог. м"),
        ("Сборка электрощита до 24 модулей", "от 9 000 ₽"),
        ("Установка розеток и выключателей", "от 400 ₽/шт"),
        ("Монтаж освещения", "от 600 ₽/шт"),
    ],
    "electrical-panels": [
        ("Сборка щита до 12 модулей", "от 6 000 ₽"),
        ("Сборка щита до 24 модулей", "от 9 000 ₽"),
        ("Сборка щита до 36 модулей", "от 13 000 ₽"),
        ("Установка автомата 1П", "от 600 ₽/шт"),
    ],
    "wiring": [
        ("Прокладка кабеля в штробе", "от 160 ₽/пог. м"),
        ("Штробление бетона (до 25 мм)", "от 140 ₽/пог. м"),
        ("Штробление кирпича (до 25 мм)", "от 220 ₽/пог. м"),
        ("Монтаж распределительной коробки", "от 500 ₽/шт"),
    ],
    "lighting": [
        ("Установка точечного светильника", "от 450 ₽/шт"),
        ("Установка люстры", "от 700 ₽/шт"),
        ("Монтаж выключателя", "от 400 ₽/шт"),
        ("Подсветка ниши/потолка", "от 800 ₽/пог. м"),
    ],
    "sockets-switches": [
        ("Установка розетки", "от 400 ₽/шт"),
        ("Установка выключателя", "от 400 ₽/шт"),
        ("Перенос розетки", "от 1 600 ₽/шт"),
        ("Замена существующей розетки", "от 300 ₽/шт"),
    ],
    "equipment-connection": [
        ("Подключение варочной панели", "от 1 200 ₽"),
        ("Подключение духового шкафа", "от 1 000 ₽"),
        ("Подключение вытяжки", "от 900 ₽"),
        ("Подключение водонагревателя", "от 1 500 ₽"),
    ],
    "power-supply": [
        ("Монтаж вводной линии", "от 2 000 ₽"),
        ("Организация распределения нагрузок", "от 5 000 ₽"),
        ("Монтаж уличного освещения", "от 1 500 ₽/шт"),
        ("Модернизация электроснабжения", "от 6 000 ₽"),
    ],
    "repair-modernization": [
        ("Диагностика неисправности", "от 1 500 ₽"),
        ("Ремонт участка проводки", "от 1 500 ₽"),
        ("Замена автомата", "от 600 ₽/шт"),
        ("Модернизация сети", "от 4 000 ₽"),
    ],
    "complete-electrical-installation": [
        ("Электрика в студии до 30 м² (черновая)", "от 50 000 ₽"),
        ("Электрика в 1-комнатной квартире", "от 60 000 ₽"),
        ("Электрика в частном доме под ключ", "от 30 000 ₽"),
        ("Электрика в офисе (до 20 точек)", "от 25 000 ₽"),
    ],
}


def build_section(slug: str) -> str:
    items = PRICES[slug]
    rows = "".join(
        f"<tr><td>{escape(name)}</td><td>{escape(price)}</td></tr>"
        for name, price in items
    )
    return (
        '\n<section class="prices-section">'
        '<div class="container">'
        '<h2>Цены на услуги</h2>'
        '<p class="lead">Ориентировочные расценки. Точная стоимость '
        'согласовывается после обсуждения задачи и осмотра объекта.</p>'
        '<table class="price-table">'
        '<thead><tr><th>Работа</th><th>Стоимость</th></tr></thead>'
        f'<tbody>{rows}</tbody>'
        '</table>'
        '<p style="color:var(--muted);font-size:14px;margin:14px 0 0;">'
        'Цены указаны как ориентир и не являются публичной офертой.</p>'
        '</div></section>\n'
    )


PRICE_CSS = """
/* ВОЛЬТ71: таблица цен */
.price-table {
  width: 100%;
  border-collapse: collapse;
  border: 1px solid var(--line);
  border-radius: 10px;
  overflow: hidden;
}
.price-table th,
.price-table td {
  padding: 12px 16px;
  text-align: left;
  border-bottom: 1px solid var(--line);
  font-size: 15px;
}
.price-table th {
  background: var(--panel);
  color: var(--yellow);
  font-weight: 700;
}
.price-table td {
  color: var(--text);
}
.price-table tbody tr:last-child td {
  border-bottom: 0;
}
"""


def add_prices(html: str, slug: str) -> str:
    if 'class="prices-section"' in html:
        return html  # уже добавлен
    section = build_section(slug)
    # Вставляем перед блоком контактов
    marker = '<div class="container"><div class="contact">'
    if marker in html:
        return html.replace(marker, section + marker, 1)
    # Если контактного блока нет — перед seo-details/seo-related или перед </main>
    for m in ('<section class="seo-details"', '<section class="seo-related"', "</main>"):
        if m in html:
            return html.replace(m, section + m, 1)
    return html + section


def add_price_styles(html: str) -> str:
    if ".price-table" in html:
        return html
    if "</style>" in html.lower():
        idx = html.lower().find("</style>")
        return html[:idx] + PRICE_CSS + html[idx:]
    return html


def main():
    paths = [(slug, ROOT / "services" / slug / "index.html") for slug in PRICES]
    missing = [str(p.relative_to(ROOT)) for _, p in paths if not p.is_file()]
    if missing:
        print("Не найдены файлы:\n- " + "\n- ".join(missing), file=sys.stderr)
        sys.exit(1)

    backup = ROOT / ".seo-backup" / f"prices-{RUN_ID}"
    backup.mkdir(parents=True, exist_ok=False)

    updated = 0
    for slug, path in paths:
        rel = path.relative_to(ROOT)
        dest = backup / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, dest)

        html = path.read_text(encoding="utf-8")
        new_html = add_prices(html, slug)
        new_html = add_price_styles(new_html)
        if new_html != html:
            path.write_text(new_html, encoding="utf-8")
            updated += 1
            print(f"  ✓ {slug}")
        else:
            print(f"  – {slug} (уже есть)")

    print(f"\nГотово. Обновлено страниц: {updated}.")
    print(f"Резервные копии: {backup}/")
    print("Проверьте diff и локальный просмотр перед пушем.")


if __name__ == "__main__":
    main()