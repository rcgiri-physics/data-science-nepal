"""Unit quizzes: check them, turn them into printable pages, and export them for Moodle.

Each unit's quiz.yml lists questions of two types:

    - id: q1                      # short answer
      lesson: 1
      type: short
      question: What is a bin?
      answer: A range of values counted together.

    - id: c1                      # multiple choice (auto-markable)
      lesson: 2
      type: choice
      question: Which number describes a typical family best?
      options: [The mean, Rs 43,500, The median, Rs 15,000, ...]
      answer: The median, Rs 15,000   # must be one of the options, word for word
      why: One extreme value drags the mean up.

Usage:
    python tools/quizzes.py --check            # CI: every quiz is valid
    python tools/quizzes.py --gift dist/quiz   # Moodle GIFT files, one per unit (import via Question bank > Import)

The website build (tools/build_site.py) calls quiz_page() and answers_page() to add a printable quiz and an answer
key next to each chapter.
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
TYPES = {"short", "choice"}
LETTERS = "ABCDEF"


def load(unit: Path) -> dict:
    return yaml.safe_load((unit / "quiz.yml").read_text(encoding="utf-8"))


def problems_in(unit: Path) -> list[str]:
    rel = unit.relative_to(ROOT).as_posix()
    quiz = load(unit)
    out, seen = [], set()
    for q in quiz.get("questions") or []:
        qid = q.get("id", "?")
        where = f"{rel} {qid}"
        if qid in seen:
            out.append(f"{where}: duplicate id")
        seen.add(qid)
        if q.get("type") not in TYPES:
            out.append(f"{where}: type must be one of {sorted(TYPES)}")
        if not q.get("question") or not q.get("answer"):
            out.append(f"{where}: needs a question and an answer")
        if q.get("type") == "choice":
            options = q.get("options") or []
            if not 2 <= len(options) <= len(LETTERS):
                out.append(f"{where}: a choice question needs 2 to {len(LETTERS)} options")
            if len(set(options)) != len(options):
                out.append(f"{where}: options repeat")
            if q.get("answer") not in options:
                out.append(f"{where}: the answer must be one of the options, word for word")
    return out


def units() -> list[Path]:
    return sorted(ROOT.glob("curriculum/grade-*/unit-*"))


# --------------------------------------------------------------------------------------------- pages
def quiz_page(unit: Path) -> str:
    quiz = load(unit)
    lines = [f"# Unit quiz: {quiz['title']}", "",
             "Name or code: ______________________ Date: ____________", "",
             "Answer every question. For multiple choice, circle one letter. Answers are on the "
             "[answer key](quiz-answers.md) page.", ""]
    for n, q in enumerate(quiz["questions"], start=1):
        lines.append(f"**{n}.** {q['question']} *(Lesson {q['lesson']})*")
        lines.append("")
        if q["type"] == "choice":
            for letter, option in zip(LETTERS, q["options"]):
                lines.append(f"- **{letter}.** {option}")
        else:
            lines.append("_____________________________________________________________________________")
        lines.append("")
    return "\n".join(lines)


def answers_page(unit: Path) -> str:
    quiz = load(unit)
    lines = [f"# Answer key: {quiz['title']}", "", "Back to the [quiz](quiz.md).", "",
             "| # | Lesson | Answer | Why |", "|---|---|---|---|"]
    for n, q in enumerate(quiz["questions"], start=1):
        answer = str(q["answer"])
        if q["type"] == "choice":
            answer = f"**{LETTERS[q['options'].index(answer)]}.** {answer}"
        why = q.get("why", "")
        lines.append(f"| {n} | {q['lesson']} | {_cell(answer)} | {_cell(why)} |")
    return "\n".join(lines) + "\n"


def _cell(text: str) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


# --------------------------------------------------------------------------------------------- Moodle GIFT
def _gift(text: str) -> str:
    out = str(text).replace("\\", "\\\\")
    for ch in "~=#{}:":
        out = out.replace(ch, "\\" + ch)
    return out


def gift(unit: Path) -> str:
    quiz = load(unit)
    category = f"$CATEGORY: data-science-nepal/{quiz['unit']}"
    blocks = [f"// {quiz['title']} ({quiz['unit']}), from data-science-nepal, CC BY 4.0", category, ""]
    for q in quiz["questions"]:
        title = f"::{_gift(quiz['unit'] + ' ' + q['id'])}::"
        if q["type"] == "choice":
            choices = " ".join(("=" if o == q["answer"] else "~") + _gift(o) for o in q["options"])
            feedback = f" ####{_gift(q['why'])}" if q.get("why") else ""
            blocks.append(f"{title}{_gift(q['question'])} {{ {choices}{feedback} }}")
        else:
            # Short answers need a teacher to mark them, so they become essay questions with the model answer as
            # feedback for the teacher.
            blocks.append(f"{title}{_gift(q['question'])} {{ ####Model answer: {_gift(q['answer'])} }}")
        blocks.append("")
    return "\n".join(blocks)


def main() -> int:
    if "--gift" in sys.argv:
        out = Path(sys.argv[sys.argv.index("--gift") + 1])
        out.mkdir(parents=True, exist_ok=True)
        for unit in units():
            name = unit.relative_to(ROOT / "curriculum").as_posix().replace("/", "-")
            (out / f"{name}.gift").write_text(gift(unit), encoding="utf-8")
        print(f"wrote {len(units())} GIFT files to {out}")
        return 0
    problems = [p for unit in units() for p in problems_in(unit)]
    if problems:
        print("Quiz problems:")
        print("\n".join("  - " + p for p in problems))
        return 1
    counts = {"short": 0, "choice": 0}
    for unit in units():
        for q in load(unit)["questions"]:
            counts[q["type"]] += 1
    print(f"OK: {len(units())} quizzes, {counts['short']} short-answer and {counts['choice']} multiple-choice questions")
    return 0


if __name__ == "__main__":
    sys.exit(main())
