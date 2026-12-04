# Contributing

Thank you for helping. Corrections, new chapters and translations are all welcome, in English or Bahasa
Indonesia. Bahasa Indonesia: [CONTRIBUTING.id.md](CONTRIBUTING.id.md).

For a small fix (a typo, a broken link), edit the file on GitHub and open a pull request. For anything
larger, open an issue first so the work is not done twice.

## Set up

```bash
git clone https://github.com/osgeoid/gdal-oneliners.git
cd gdal-oneliners
conda env create -f environment.yml
conda activate gdal-oneliners
python tools/site.py preview
```

You also need [Quarto](https://quarto.org/docs/get-started/) 1.11 or later on your PATH. `preview` opens
the site in your browser and reloads it as you save.

## Write or change a chapter

- Start a new chapter as `en/NN-name.ipynb` (`id/` for Indonesian, `.qmd` for a page without code) and add its
  slug, title and summary to `tutorial.yml`.
- Follow the shape and house style of the written chapters: front matter with `glance` (and how the chapter follows from the one before),
  learning objectives, a warm-up of a few short commands without SQL, numbered sections, "Look before moving on" after outputs, a checkpoint at the
  end, troubleshooting, what comes next.
- **Use plain, literal language,** in titles and in the text: no idioms, no metaphors, and no files or programs that "know" or "want" something.
- **Measure it or cite it.** Every number and fact comes from a cell output in the same chapter or
  from a row of `ledger.md`, cited in the text as "ledger L1". Add the row first, then the sentence.
- Command lines go in cells that start with `%%line` (see `src/oneline.py`), exactly as a reader would paste them into a
  terminal. Follow the rules of Chapter 1, section 5, then run `python tools/test_lines.py en/NN-name.ipynb`: it runs
  every line in each shell on your computer and compares the results.
- Give every figure alternative text: a `#| fig-alt: "..."` line at the top of the cell that draws it.
- Before you commit a notebook, restart the kernel and run all cells, so the saved outputs are complete
  and in order. Keep data out of the repository, apart from small files in `sample-data/`.

## Choose colours

The pictures are drawn with small colour files in `sample-data/chNN/`. Their first line says what they are for, and
`python tools/check_colours.py` measures whether they keep that promise (ledger L49, L50):

- `# ramp: from 0` is for a quantity. Lightness must rise with the value, in even steps. On a dark background high values are light.
- `# order: 2 3 4` is for classes with an order, such as storm categories. Lightness must follow the order.
- `# apart: 3 4 5` is for classes without an order. They must stay different with red-green colour blindness.

Data around a middle value (more or less than normal) need two hues that meet in a light, neutral colour. Missing or assumed
values are grey. `python tools/check_colours.py ramp ...` makes a new ramp in a colour space that follows the eye.

## Translate a chapter

1. `python tools/translations.py` lists every chapter, its source language, and the state of its
   translation: current, stale, unstamped or missing.
2. To start a missing translation: `python tools/translations.py start id/NN-name`. This copies the
   source chapter as a starting point.
3. Translate the text, the alt texts of the pictures and the comments that explain a step; keep code, file names, commands
   and links as they are. Add the title in the other language to `tutorial.yml`.
4. When it is finished, record which version of the source you translated:
   `python tools/translations.py stamp id/NN-name`.

To correct a sentence of an existing translation, edit the chapter in `id/` directly. To bring a stale translation up to
date, compare the source with its previous version (`git log -p` on the source file lists its changes; start from those
made after the last stamp), update the translation, then stamp it again.

## Before opening a pull request

```bash
python tools/site.py render
```

This prepares the generated pages, checks notebook sizes, renders the site and checks it. It should end
with `check_site: ok`. The same checks run on GitHub for every pull request.

## Files you should not edit

`tools/prepare.py` writes these before every render, and they are not committed: `_nav.yml`,
`_translation-status.json`, `en/_chapters.md`, `id/_chapters.md`, `en/untranslated/`,
`id/untranslated/`, `en/sources.qmd`, `id/sources.qmd`. Edit `tutorial.yml` and `ledger.md` instead.
