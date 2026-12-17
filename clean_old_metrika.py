#!/usr/bin/env python3
"""
ВОЛЬТ71 — удаление старого блока Яндекс Метрики (115077092) из всех HTML-файлов.
Оставляет только новый счётчик 115164067.
Запускать из корня репозитория volt71-site-clone:
    python clean_old_metrika.py
"""
from pathlib import Path
from datetime import datetime
import re
import shutil
import sys

ROOT = Path.cwd()
RUN_ID = datetime.now().strftime("%Y%m%d-%H%M%S")

OLD_ID = "115077092"

def remove_old(html: str) -> str:
    # Удаляем блок с комментариями, если внутри есть старый ID
    block_re = re.compile(
        r"<!--\s*Yandex\.Metrika counter\s*-->[\s\S]*?<!--\s*/Yandex\.Metrika counter\s*-->",
        re.IGNORECASE,
    )

    def repl(match):
        block = match.group(0)
        if OLD_ID in block and "115164067" not in block:
            return ""  # удаляем старый блок
        return block

    html = block_re.sub(repl, html)

    # Если остались отдельные строки со старым ID — удаляем их (только строки, где есть 115077092 и нет 115164067)
    lines = []
    for line in html.splitlines():
        if OLD_ID in line and "115164067" not in line:
            continue
        lines.append(line)
    return "\n".join(lines)

def main():
    html_files = sorted(ROOT.glob("*.html")) + sorted((ROOT / "services").glob("*/index.html"))
    if not html_files:
        print("HTML-файлы не найдены. Запустите скрипт из корня репозитория.", file=sys.stderr)
        sys.exit(1)

    backup = ROOT / ".seo-backup" / f"clean-metrika-{RUN_ID}"
    backup.mkdir(parents=True, exist_ok=False)

    cleaned = 0
    for path in html_files:
        rel = path.relative_to(ROOT)
        dest = backup / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, dest)

        html = path.read_text(encoding="utf-8")
        new_html = remove_old(html)
        if new_html != html:
            path.write_text(new_html, encoding="utf-8")
            cleaned += 1
            print(f"  ✓ {rel}")
        else:
            print(f"  – {rel} (старый блок не найден)")

    print(f"\nГотово. Очищено страниц: {cleaned}.")
    print(f"Резервные копии: {backup}/")

if __name__ == "__main__":
    main()