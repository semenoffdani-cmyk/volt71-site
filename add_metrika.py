#!/usr/bin/env python3
"""
ВОЛЬТ71 — установка кода Яндекс Метрики на все HTML-страницы.
Запускать из корня репозитория volt71-site-clone:
    python add_metrika.py
"""
from pathlib import Path
from datetime import datetime
import shutil
import sys

ROOT = Path.cwd()
RUN_ID = datetime.now().strftime("%Y%m%d-%H%M%S")

# === ВСТАВЬТЕ СЮДА ВАШ КОД СЧЁТЧИКА ИЗ МЕТРИКИ (ID 115077092) ===
METRIKA_CODE = """
<!-- Yandex.Metrika counter -->
<script type="text/javascript">
    (function(m,e,t,r,i,k,a){
        m[i]=m[i]||function(){(m[i].a=m[i].a||[]).push(arguments)};
        m[i].l=1*new Date();
        for (var j = 0; j < document.scripts.length; j++) {if (document.scripts[j].src === r) { return; }}
        k=e.createElement(t),a=e.getElementsByTagName(t)[0],k.async=1,k.src=r,a.parentNode.insertBefore(k,a)
    })(window, document,'script','https://mc.yandex.ru/metrika/tag.js', 'ym');

    ym(115077092, 'init', {clickmap:true, referrer: document.referrer, url: location.href, accurateTrackBounce:true, trackLinks:true});
</script>
<noscript><div><img src="https://mc.yandex.ru/watch/115077092" style="position:absolute; left:-9999px;" alt="" /></div></noscript>
<!-- /Yandex.Metrika counter -->
"""

def insert_metrika(html: str) -> str:
    if "mc.yandex.ru/metrika" in html:
        return html  # уже установлен
    if "</head>" in html.lower():
        idx = html.lower().find("</head>")
        return html[:idx] + METRIKA_CODE + html[idx:]
    if "</body>" in html.lower():
        idx = html.lower().find("</body>")
        return html[:idx] + METRIKA_CODE + html[idx:]
    return html + METRIKA_CODE

def main():
    html_files = sorted(ROOT.glob("*.html")) + sorted((ROOT / "services").glob("*/index.html"))
    if not html_files:
        print("HTML-файлы не найдены. Запустите скрипт из корня репозитория.", file=sys.stderr)
        sys.exit(1)

    backup = ROOT / ".seo-backup" / f"metrika-{RUN_ID}"
    backup.mkdir(parents=True, exist_ok=False)

    updated = 0
    for path in html_files:
        rel = path.relative_to(ROOT)
        dest = backup / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, dest)

        html = path.read_text(encoding="utf-8")
        new_html = insert_metrika(html)
        if new_html != html:
            path.write_text(new_html, encoding="utf-8")
            updated += 1
            print(f"  ✓ {rel}")
        else:
            print(f"  – {rel} (уже установлен)")

    print(f"\nГотово. Обновлено страниц: {updated}.")
    print(f"Резервные копии: {backup}/")

if __name__ == "__main__":
    main()
