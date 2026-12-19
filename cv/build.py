#!/usr/bin/env python3
"""Собирает резюме из cv/cv.ru.md в _site/index.html и _site/<PDF_NAME>."""
import datetime
import html
import re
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


JOB_RE = re.compile(
    r"<h3>(?P<company>.*?) — (?P<role>.*?)</h3>\s*<p class=\"period\">(?P<period>.*?)</p>", re.S)
STACK_RE = re.compile(r'<p class="stack">(.*?)</p>', re.S)


def enhance(body: str) -> str:
    """Шапки вакансий (компания, роль, сроки) и стек плашками."""
    body = JOB_RE.sub(
        lambda m: ('<header class="job">'
                   f'<h3>{m["company"]} <span class="role">{m["role"]}</span></h3>'
                   f'<span class="period">{m["period"]}</span></header>'),
        body)
    body = STACK_RE.sub(
        lambda m: '<ul class="tags">' + "".join(
            f"<li>{t.strip()}</li>" for t in m[1].split(",") if t.strip()) + "</ul>",
        body)
    return body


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
    md = markdown.Markdown(extensions=["attr_list", "def_list", "sane_lists", "smarty"],
                           extension_configs={"smarty": {"smart_quotes": False}})
    body = enhance(md.convert(SOURCE.read_text(encoding="utf-8")))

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
