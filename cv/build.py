#!/usr/bin/env python3
"""Собирает резюме из cv/cv.ru.md в _site/index.html и _site/<PDF_NAME>."""
import datetime
import html
import shutil
import subprocess
import sys
from pathlib import Path

import markdown
from weasyprint import HTML

CV_DIR = Path(__file__).resolve().parent
ROOT = CV_DIR.parent
OUT = ROOT / "_site"
SOURCE = CV_DIR / "cv.ru.md"
ASSETS = ["style.css", "photo.jpg"]
PDF_NAME = "gogushev-cv.pdf"
TITLE = "Саид Гогушев — DevOps-инженер"
DESCRIPTION = "Резюме: DevOps / Linux-инженер, Москва"

MONTHS = ["января", "февраля", "марта", "апреля", "мая", "июня", "июля",
          "августа", "сентября", "октября", "ноября", "декабря"]


def updated_date() -> datetime.date:
    """Дата последнего коммита, менявшего резюме; без git — сегодня."""
    try:
        out = subprocess.run(
            ["git", "log", "-1", "--format=%cs", "--", str(SOURCE)],
            cwd=ROOT, capture_output=True, text=True, check=True,
        ).stdout.strip()
        if out:
            return datetime.date.fromisoformat(out)
    except (OSError, subprocess.CalledProcessError, ValueError):
        pass
    return datetime.date.today()


def page(body: str, updated: datetime.date) -> str:
    date = f"{updated.day} {MONTHS[updated.month - 1]} {updated.year}"
    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(TITLE)}</title>
<meta name="description" content="{html.escape(DESCRIPTION)}">
<link rel="stylesheet" href="style.css">
</head>
<body>
<main class="cv">
<nav class="toolbar"><a href="{PDF_NAME}" download>Скачать PDF</a></nav>
{body}
<footer>Обновлено {date}</footer>
</main>
</body>
</html>
"""


def main() -> int:
    md = markdown.Markdown(extensions=["attr_list", "sane_lists", "smarty"],
                           extension_configs={"smarty": {"smart_quotes": False}})
    body = md.convert(SOURCE.read_text(encoding="utf-8"))

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    for name in ASSETS:
        shutil.copy2(CV_DIR / name, OUT / name)

    index = OUT / "index.html"
    index.write_text(page(body, updated_date()), encoding="utf-8")
    HTML(filename=str(index)).write_pdf(OUT / PDF_NAME)

    print(f"built {index} and {OUT / PDF_NAME}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
