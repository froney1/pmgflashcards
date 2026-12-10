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

Plain **HTML, CSS and JavaScript**: no framework, no build step, no database. Card data lives in one tab-separated (`.tsv`) file per deck, which the page loads with `fetch()`. Your place in each deck is saved in the browser with `localStorage`.

## Project structure

```
pmgflashcards/
├── flashcard-app/              # The website (this folder is what gets published)
│   ├── index.html              # Landing page
│   ├── selection.html          # Chapter picker
│   ├── selection_ch3.html      # Chapter 3 lesson picker
│   ├── flashcards.html         # Study page
│   ├── script.js               # Loads a deck, flips cards, handles navigation, saves your place
│   ├── style.css               # Styles shared by every page
│   ├── landing.css             # Styles for the landing page only
│   ├── selection.css           # Styles for the chapter picker only
│   ├── selection_ch3.css       # Styles for the Chapter 3 picker only
│   ├── flashcards_ch*.tsv      # Card data, one file per deck
│   └── *.jpg / *.png           # Images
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

The finished `.tsv` decks are already in `flashcard-app/`, so nothing needs to be generated to run the site.

They were built in two steps with Python scripts:
1. Scan each *Preach My Gospel* chapter for its scripture references.
2. Look up each verse's text in the scriptures on churchofjesuschrist.org.

Those scripts were removed from the repo to keep it focused on the website, but they're still in the commit history.

**To add a deck by hand:** create a `.tsv` file in the format above, put it in `flashcard-app/`, add a link to it in `selection.html`, and add its name to the `VALID_DECKS` list in `script.js`.

## Deployment

The site is hosted for free on **GitHub Pages**. The GitHub Actions workflow in `.github/workflows/pages.yml` publishes the `flashcard-app/` folder on every push to `main`, so changes go live within about a minute.

## Credits

Scripture text comes from the scriptures on [churchofjesuschrist.org](https://www.churchofjesuschrist.org/study/scriptures). This is an independent study project and isn't affiliated with or endorsed by The Church of Jesus Christ of Latter-day Saints.
