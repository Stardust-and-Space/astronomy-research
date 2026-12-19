# Contributing to Astronomy Research

Welcome, fellow stargazer. We do open source astronomy research, which means anyone can check our work and anyone can improve it. That includes you.

## What helps most

* **Replications.** Rerun an analysis, tell us if you got the same answer. A "same result" report is valuable. A "different result" report is gold.
* **New questions.** Add an idea or open a research proposal issue.
* **Better code and plots.** Clearer scripts, faster queries, figures a beginner can read.
* **New datasets.** Public data with a clear license and a documented way to fetch it.
* **Bug fixes and typos,** in code, READMEs and metadata.

You do not need a degree. You need curiosity and a willingness to show your work.

## The rules of the ship

1. **Show the data trail.** Every dataset needs its source, query or link, access date and license in the project's `data/README.md`.
2. **Keep the repo light.** Commit small files only. For big data, commit the download script and a checksum.
3. **Make it rerunnable.** Numbered scripts (`01_download.py`, `02_clean.py`, ...) should take a stranger from nothing to your figures.
4. **Pin your environment.** Include an `environment.yml` or `requirements.txt` with versions.
5. **Say what you did not show.** Every project README names its limits. Selection effects, small samples and missing data belong there.
6. **Cite everything.** Papers, datasets and software go in `references.bib`. Use the acknowledgment each archive asks for.
7. **No invented results.** Never edit numbers by hand. If a figure changes, the script changes.
8. **Own your AI assistance.** If a tool helped write code or text, say so in the pull request, and check every number and citation yourself.

## How to send a contribution

1. Open an issue first for anything big, so we can say "yes, go" or "someone is already on it."
2. Fork the repo and make a branch such as `fix/transit-count-query`.
3. Make one focused change and rerun the scripts it touches.
4. Write commit messages that say what and why, for example `Add Gaia query for nearby stars within 100 parsecs`.
5. Open a pull request and fill in the template.

## Review

Reviewers rerun your code, check your sources and read your limits section. Reviews are conversations, not exams. Maintainers are volunteers, so a nudge after a week is fine.

## Licenses

By contributing, you agree that your code is shared under the [MIT License](LICENSE) and your figures, text and data under [CC BY 4.0](LICENSE-CONTENT.md), unless a dataset's own terms say otherwise.

## Be kind

We follow the [Stardust & Space Code of Conduct](https://github.com/Stardust-and-Space/.github/blob/main/CODE_OF_CONDUCT.md). Disagree with ideas, never with people.
