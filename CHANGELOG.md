# Changelog

All notable changes to this course are listed here, newest first. Versions follow the releases on
[GitHub](https://github.com/rcgiri-physics/data-science-nepal/releases). What is planned next is in
[ROADMAP.md](ROADMAP.md).

## Unreleased

### Added
- Printable worksheets with answer keys for Grade 8 Units 2 to 8 (Unit 1 already had two), so every no-code
  Grade 8 unit can run without computers. Each teacher guide lists its worksheet under Materials.
- A self-check table before the practice exercises in every chapter (book and website), built from the chapter's own
  "I can…" goals, with Yes / Nearly / Not yet boxes and what to do for each Not yet.
- 120 multiple-choice questions (3 per unit), each built around a common misconception from the teacher guide, with
  a one-line explanation. `quiz.yml` now supports `type: choice`.
- A printable quiz page and an answer key for every unit on the website, linked from the chapter, plus a Moodle
  (GIFT) file per unit. `python tools/quizzes.py --gift dist/quiz` writes them all; CI checks every quiz.
- A spell check (codespell) in CI, configured in `pyproject.toml`.
- This changelog.
- Status badges (CI, site, latest release, licences) at the top of the README.
- Link-preview (Open Graph) tags on the website, using `docs/assets/social-preview.png`.
- Dependabot updates for GitHub Actions and Python packages, grouped into one monthly PR each.
- 13 figures in the Grade 8 chapters (Units 4 to 7): dot plots, bar charts, a histogram, the child-mortality line
  graph, pie versus bar, a truncated-axis example, mean and median, skew shapes, counts versus rates and more. They
  are drawn by `tools/make_figures.py` from the synthetic tables and the numbers in the chapters, and each has alt text.
- The website now shows the output of every chapter example (printed text, result tables and 22 charts), as the PDF
  book already did.
- An "Open the notebook in your browser" button on each of the 28 chapters that has a notebook, linking straight to
  that notebook in the site's JupyterLite.
- Charts drawn by chapter code get alt text built from their kind, title and axis labels, in the book and on the site.

### Changed
- The weekly link check now opens an issue (or comments on the open one) when it finds broken links, instead of
  always passing.
- ROADMAP.md now says the current release is v0.2.0.
- In Grade 8 Units 4 and 6, three text-drawn charts (made of block characters) are replaced by real figures.

### Fixed
- Bulleted lists that follow a paragraph line now render as lists on the website instead of running into the
  paragraph ("Rules: * bars have ... * the value axis ...").

### Removed
- `.jupyterlite.doit.db`, a JupyterLite build cache that had been committed by mistake (now in `.gitignore`).

## v0.2.0 (2026-10-12): Data Science from Nepal, the book

### Added
- All 40 chapters expanded (about 92,000 words) with worked examples, common mistakes, unit summaries, graded practice
  exercises with answers, and exercises with real data.
- The book in two editions, student and teacher, built as PDFs by `tools/build_book.py` and attached to the release.
- A teaching handbook (`book/teaching/`), an "After Grade 12" part (`book/beyond/`), appendices and an expanded glossary.
- A directory of 20 free real datasets with licences and offline fallbacks (`docs/datasets/free-datasets.md`).
- CI checks that the code printed in chapters runs, and a workflow that builds the book PDFs.
- Full check-question sets for every unit quiz, and real-data pointer cells in the notebooks.
- Social preview image, README quick links and an originality check (`docs/originality-check.md`).

### Changed
- Display title is now "Data Science from Nepal", and the course is open to learners everywhere.
- AI assistance in drafting is disclosed in the README.

## v0.1.0 (2026-10-08): first release

### Added
- 40 units across Grades 8 to 12 (123 lessons) with teacher guides, projects, quizzes and 28 runnable notebooks.
- Flagship units Grade 8 Unit 1 and Grade 9 Unit 3, with Nepali chapters and worksheets.
- Dataset cards with licences, synthetic practice tables, an offline school bundle, the website and in-browser Python
  (JupyterLite).
- Capstone kit, Beyond-Grade-12 chapter, teacher training outline, pilot protocol, and CDC alignment documents.
