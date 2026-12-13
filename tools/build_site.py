"""Assemble the website source and build it with MkDocs (and optionally JupyterLite).

MkDocs wants everything under one docs folder; this repo keeps curriculum/ and datasets/ at the top level, so we stage a
copy in .site_src/ and build from there.

Usage:
    python tools/build_site.py            # builds site/
    python tools/build_site.py --lite     # also builds JupyterLite into site/lite (needs jupyterlite-core + pyodide kernel)
    python tools/build_site.py --no-run   # do not run chapter code (faster drafts; pages show code without output)

Like the book, the site runs the Python and SQL examples in each chapter on the synthetic data and shows their output,
result tables and charts under each example. Charts are saved as PNG files next to the staged chapter.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from build_book import Runner, add_self_check, shift_headings, with_outputs
from quizzes import answers_page, gift, quiz_page

ROOT = Path(__file__).resolve().parent.parent
STAGE = ROOT / ".site_src"
SKIP = shutil.ignore_patterns("__pycache__", ".ipynb_checkpoints", ".gitkeep")


def stage() -> None:
    if STAGE.exists():
        shutil.rmtree(STAGE)
    shutil.copytree(ROOT / "docs", STAGE, ignore=SKIP)
    shutil.copytree(ROOT / "curriculum", STAGE / "curriculum", ignore=SKIP)
    shutil.copytree(ROOT / "datasets", STAGE / "datasets", ignore=shutil.ignore_patterns("raw", "__pycache__"),
                    dirs_exist_ok=True)  # merges with docs/datasets (the free-datasets directory)
    shutil.copytree(ROOT / "community", STAGE / "community", ignore=SKIP)
    shutil.copytree(ROOT / "pilots", STAGE / "pilots", ignore=SKIP)
    shutil.copytree(ROOT / "book", STAGE / "book", ignore=SKIP)
    for f in ("README.md", "ROADMAP.md", "CONTRIBUTING.md", "GOVERNANCE.md", "ATTRIBUTION.md", "THIRD_PARTY.md",
              "CODE_OF_CONDUCT.md", "LICENSE-CONTENT.md"):
        shutil.copy(ROOT / f, STAGE / f)
    # README.md is the site home
    (STAGE / "index.md").write_text((ROOT / "README.md").read_text(encoding="utf-8"), encoding="utf-8")
    add_quizzes()
    for page in STAGE.rglob("*.md"):
        # python-markdown needs a blank line before a list that follows a paragraph line; without it the bullets
        # run into the paragraph as "text: * item * item". The book build fixes this the same way.
        text = page.read_text(encoding="utf-8")
        page.write_text(shift_headings(text, 0, None), encoding="utf-8")
    if "--lite" in sys.argv:
        add_notebook_buttons()
    if "--no-run" not in sys.argv:
        add_outputs()


def add_quizzes() -> None:
    """Each unit gets a printable quiz page, an answer key and a Moodle (GIFT) file, linked from the chapter."""
    for unit in sorted((ROOT / "curriculum").glob("grade-*/unit-*")):
        staged = STAGE / unit.relative_to(ROOT)
        quiz = quiz_page(unit) + "\nFor Moodle: [download this quiz as a GIFT file](quiz.gift) and import it in the question bank.\n"
        (staged / "quiz.md").write_text(quiz, encoding="utf-8")
        (staged / "quiz-answers.md").write_text(answers_page(unit), encoding="utf-8")
        (staged / "quiz.gift").write_text(gift(unit), encoding="utf-8")
        chapter = staged / "chapter.md"
        text = add_self_check(chapter.read_text(encoding="utf-8")).rstrip("\n")
        chapter.write_text(text + "\n\n**Unit quiz:** [printable quiz](quiz.md) · [answer key](quiz-answers.md)\n",
                           encoding="utf-8")


NOTEBOOK_LINE = re.compile(r"^\*\*Notebook:\*\* `notebooks/([\w-]+\.ipynb)`", re.M)


def add_notebook_buttons() -> None:
    """Put an "Open in JupyterLite" button above each chapter's **Notebook:** line, so learners get to the running
    notebook in one click. JupyterLite is built into site/lite only with --lite."""
    for chapter in sorted(STAGE.glob("curriculum/grade-*/unit-*/chapter.md")):
        unit = chapter.parent.relative_to(STAGE).as_posix()

        def button(m: re.Match) -> str:
            # chapter.md is served at curriculum/grade-XX/unit-YY/chapter/, four levels below the site root
            url = f"../../../../lite/notebooks/index.html?path={unit}/notebooks/{m.group(1)}"
            return (f'[Open the notebook in your browser]({url}){{ .md-button .md-button--primary '
                    f'title="Runs Python in this browser tab with JupyterLite; the first load downloads about 70 MB" }}'
                    f"\n\n{m.group(0)}")

        text = chapter.read_text(encoding="utf-8")
        chapter.write_text(NOTEBOOK_LINE.sub(button, text), encoding="utf-8")


def add_outputs() -> None:
    """Run each staged chapter's examples and write their output (text, tables, charts) into the page."""
    old_cwd = Path.cwd()
    with tempfile.TemporaryDirectory() as tmp:
        workdir = Path(tmp)
        for csv in (ROOT / "datasets").glob("*/clean/*.csv"):
            shutil.copy(csv, workdir / csv.name)
        try:
            for chapter in sorted(STAGE.glob("curriculum/grade-*/unit-*/chapter.md")):
                # chapter.md is served at .../chapter/, so "../" is the unit folder
                runner = Runner(workdir, figure_dir=chapter.parent / "chapter-output", figure_url="../chapter-output/")
                text = chapter.read_text(encoding="utf-8")
                chapter.write_text(with_outputs(text, runner), encoding="utf-8")
        finally:
            os.chdir(old_cwd)


def main() -> int:
    stage()
    rc = subprocess.call([sys.executable, "-m", "mkdocs", "build", "-q", "-f", str(ROOT / "mkdocs.yml")])
    if rc != 0:
        return rc
    if "--lite" in sys.argv:
        lite_src = ROOT / ".lite_contents"
        if lite_src.exists():
            shutil.rmtree(lite_src)
        lite_src.mkdir()
        shutil.copytree(ROOT / "curriculum", lite_src / "curriculum", ignore=shutil.ignore_patterns("__pycache__", "*.md"))
        shutil.copytree(ROOT / "datasets", lite_src / "datasets", ignore=shutil.ignore_patterns("raw", "scripts"))
        rc = subprocess.call(["jupyter", "lite", "build", "--contents", str(lite_src),
                              "--output-dir", str(ROOT / "site" / "lite")])
    return rc


if __name__ == "__main__":
    sys.exit(main())
