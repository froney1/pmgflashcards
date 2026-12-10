# Preach My Gospel Flashcards

A website for studying every scripture reference in *Preach My Gospel*, chapter by chapter. Each card shows a reference on the front; flip it to read the verse.

**Live site:** https://froney1.github.io/pmgflashcards/

## Features

- **1,513 flashcards** covering Chapters 1–13, with Chapter 3 split into its intro, invitations and Lessons 1–4
- **Flip to reveal:** click the card (or press Space / Enter) to see the verse text
- **Easy navigation:** Previous / Next buttons or the ← → arrow keys; the deck loops at the end
- **Progress tracking:** a progress bar and card counter (for example, `12 / 154`)
- **Readable verses:** verse numbers are bolded and each verse starts on its own line
- Works on phones, tablets and computers; nothing to install and no account needed

## Decks

| Deck | Cards | | Deck | Cards |
|---|---:|---|---|---:|
| Chapter 1 | 176 | | Chapter 5 | 129 |
| Chapter 2 | 54 | | Chapter 6 | 184 |
| Chapter 3: Intro | 11 | | Chapter 7 | 8 |
| Chapter 3: Invitation | 18 | | Chapter 8 | 26 |
| Chapter 3: Lesson 1 | 74 | | Chapter 9 | 55 |
| Chapter 3: Lesson 2 | 133 | | Chapter 10 | 74 |
| Chapter 3: Lesson 3 | 135 | | Chapter 11 | 47 |
| Chapter 3: Lesson 4 | 185 | | Chapter 12 | 19 |
| Chapter 4 | 154 | | Chapter 13 | 31 |

References to a whole chapter (no verse numbers) show *"Reference is too long. View in Gospel Library."* in place of the text.

## Built with

Plain **HTML, CSS and JavaScript**: no framework, no build step, no database. Card data lives in one tab-separated (`.tsv`) file per deck, which the page loads with `fetch()`. The card data was generated with **Python** (`requests` + `BeautifulSoup`).

## Project structure

```
pmgflashcards/
├── flashcard-app/              # The website (this folder is what gets published)
│   ├── index.html              # Landing page
│   ├── selection.html          # Chapter picker
│   ├── selection_ch3.html      # Chapter 3 lesson picker
│   ├── flashcards.html         # Study page
│   ├── script.js               # Loads a deck, flips cards, handles navigation
│   ├── style.css               # Styles
│   ├── flashcards_ch*.tsv      # Card data, one file per deck
│   └── *.jpg / *.png           # Images
├── anti_grav_pmg/              # Step 1: find the scripture references in each chapter
│   ├── extract_from_url.py
│   ├── keywords.txt            # Book names to look for (Genesis, 1 Nephi, …)
│   └── ch*_ref.csv             # Reference lists it produced
├── PMG Flashcards/             # Step 2: look up the verse text for each reference
│   └── create_flashcards.py
└── .github/workflows/pages.yml # Publishes flashcard-app/ to GitHub Pages
```

## Card file format

Each `.tsv` file has one card per line, with no header row:

```
Reference<TAB>Verse text
```

For example:

```
2 Nephi 2:6	6 Wherefore, redemption cometh in and through the Holy Messiah; for he is full of grace and truth.
```

The page picks the file from the URL: `flashcards.html?ch=5` loads `flashcards_ch5.tsv`.

## Running it locally

Browsers block `fetch()` on files opened straight from disk, so serve the folder with any local web server. With Python:

```bash
cd flashcard-app
python -m http.server 8000
```

Then open http://localhost:8000.

## How the card data was made

You only need this to rebuild or add a deck; the finished `.tsv` files are already in `flashcard-app/`.

1. **Install the dependencies**

   ```bash
   pip install -r anti_grav_pmg/requirements.txt
   ```

2. **Find the references in a chapter.** `extract_from_url.py` downloads a *Preach My Gospel* chapter page and finds every scripture reference: each book name from `keywords.txt` followed by its chapter and verse numbers. It writes them to a CSV.

   ```bash
   cd anti_grav_pmg
   python extract_from_url.py --url "<chapter page URL>" --keywords-file keywords.txt --output ch5_ref.csv
   ```

3. **Look up the verse text.** `create_flashcards.py` reads a reference list, fetches each verse from the scriptures on churchofjesuschrist.org (pausing 1.5 seconds between requests) and writes the `.tsv` deck. Set the input and output file names in `main()` at the bottom of the script, then run it from the folder that holds the reference file.

4. **Add the deck to the site.** Copy the new `.tsv` into `flashcard-app/` and add a link to it in `selection.html`.

## Deployment

The site is hosted for free on **GitHub Pages**. The GitHub Actions workflow in `.github/workflows/pages.yml` publishes the `flashcard-app/` folder on every push to `main`, so changes go live within about a minute.

## Credits

Scripture text comes from the scriptures on [churchofjesuschrist.org](https://www.churchofjesuschrist.org/study/scriptures). This is an independent study project and isn't affiliated with or endorsed by The Church of Jesus Christ of Latter-day Saints.
