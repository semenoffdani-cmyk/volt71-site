#!/usr/bin/env python3
"""
ВОЛЬТ71 — замена старого счётчика Яндекс Метрики (115077092) на новый (115164067).
Запускать из корня репозитория volt71-site-clone:
    python replace_metrika.py
"""
from pathlib import Path
from datetime import datetime
import re
import shutil
import sys

ROOT = Path.cwd()
RUN_ID = datetime.now().strftime("%Y%m%d-%H%M%S")

NEW_ID = "115164067"
OLD_ID = "115077092"

NEW_CODE = """<!-- Yandex.Metrika counter -->
<script type="text/javascript">
    (function(m,e,t,r,i,k,a){
        m[i]=m[i]||function(){(m[i].a=m[i].a||[]).push(arguments)};
        m[i].l=1*new Date();
        for (var j = 0; j < document.scripts.length; j++) {if (document.scripts[j].src === r) { return; }}
        k=e.createElement(t),a=e.getElementsByTagName(t)[0],k.async=1,k.src=r,a.parentNode.insertBefore(k,a)
    })(window, document,'script','https://mc.yandex.ru/metrika/tag.js?id=115164067', 'ym');

    ym(115164067, 'init', {ssr:true, webvisor:true, clickmap:true, ecommerce:"dataLayer", referrer: document.referrer, url: location.href, accurateTrackBounce:true, trackLinks:true});
</script>
<noscript><div><img src="https://mc.yandex.ru/watch/115164067" style="position:absolute; left:-9999px;" alt="" /></div></noscript>
<!-- /Yandex.Metrika counter -->
"""

COUNTER_RE = re.compile(
    r"<!--\s*Yandex\.Metrika counter\s*-->.*?<!--\s*/Yandex\.Metrika counter\s*-->",
    re.IGNORECASE | re.DOTALL,
)

def replace_in_html(html: str) -> str:
    if OLD_ID not in html and "mc.yandex.ru/metrika" not in html:
        # нет Метрики — добавим перед </head>, если нужно
        if "</head>" in html.lower() and NEW_ID not in html:
            idx = html.lower().find("</head>")
            return html[:idx] + NEW_CODE + html[idx:]
        return html

    # Заменяем весь блок Метрики на новый
    if COUNTER_RE.search(html):
        return COUNTER_RE.sub(NEW_CODE, html, count=1)

    # Если блока с комментариями нет, но есть старый ID — просто заменяем ID
    if OLD_ID in html:
        return html.replace(OLD_ID, NEW_ID)

    return html

def main():
    html_files = sorted(ROOT.glob("*.html")) + sorted((ROOT / "services").glob("*/index.html"))
    if not html_files:
        print("HTML-файлы не найдены. Запустите скрипт из корня репозитория.", file=sys.stderr)
        sys.exit(1)

    backup = ROOT / ".seo-backup" / f"metrika-replace-{RUN_ID}"
    backup.mkdir(parents=True, exist_ok=False)

    updated = 0
    for path in html_files:
        rel = path.relative_to(ROOT)
        dest = backup / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, dest)

        html = path.read_text(encoding="utf-8")
        new_html = replace_in_html(html)
        if new_html != html:
            path.write_text(new_html, encoding="utf-8")
            updated += 1
            print(f"  ✓ {rel}")
        else:
            print(f"  – {rel} (без изменений)")

    print(f"\nГотово. Обновлено страниц: {updated}.")
    print(f"Резервные копии: {backup}/")
    print("Проверьте, что старый ID 115077092 больше нигде не встречается:")
    print("  Select-String -Path '*.html','services\\*\\index.html' -Pattern '115077092'")

if __name__ == "__main__":
    main()