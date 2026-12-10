// ===================================================================
// script.js: THE BRAINS OF THE STUDY PAGE (flashcards.html)
// ===================================================================
//
// WHAT IS THIS FILE?
// This is a JavaScript file. JavaScript is the programming language that
// makes web pages INTERACTIVE. HTML builds the page, CSS makes it look
// nice, and JavaScript makes it DO things: respond to clicks, change text,
// load data, and remember things.
//
// WHAT THIS FILE DOES, STEP BY STEP:
//   1. Reads the web address to find out which chapter to show.
//   2. Downloads that chapter's card file (for example flashcards_ch5.tsv).
//   3. Turns the file's text into a list of cards.
//   4. Shows a card, and flips or changes cards when you click buttons or
//      press keys.
//   5. Saves which card you're on in localStorage, so you can pick up
//      where you left off next time.
//
// KEY WORDS USED IN THESE COMMENTS:
// - COMMENT: any line starting with two slashes, like this one. The
//   computer ignores it; it's a note for humans.
// - VARIABLE: a named box that holds a value, like a number or some text.
//   "let" makes a variable whose value can change later.
//   "const" (short for constant) makes one that will never be replaced.
// - STRING: a piece of text, written inside quotes: 'hello' or "hello".
// - ARRAY: an ordered list of values inside square brackets: [1, 2, 3].
//   Items are numbered starting from 0, not 1. So the first card is card
//   number 0, the second is card 1, and so on.
// - OBJECT: a group of named values inside curly braces, like
//   { reference: "Alma 32:21", verse: "..." }.
// - FUNCTION: a named set of instructions that can be run (or "called")
//   whenever needed by writing its name followed by (), like flipCard().
//   Values passed into the () are called ARGUMENTS.
// - DOM (Document Object Model): the browser's live version of the HTML
//   page that JavaScript can read and change. Changing the DOM changes
//   what you see on screen.
// - EVENT: something that happens on the page, like a click or a key
//   press. An EVENT LISTENER is code that waits for an event and runs a
//   function when it happens.
// ===================================================================


// ===================== SETTINGS THAT CHANGE AS YOU STUDY =====================
// These variables keep track of where things stand. They're created at the
// top so every function below can use them.

// Which chapter's deck to show. Starts at 1 and is replaced if the web
// address asks for a different chapter.
let currentChapter = 1;

// The list (array) of all cards in this deck. Starts empty ([]) and gets
// filled in once the card file is downloaded.
let flashcards = [];
// The position in the list of the card being shown (0 = the first card).
let currentIndex = 0;
// Whether the card is currently flipped to show the verse.
// A BOOLEAN is a value that is either true or false.
let isFlipped = false;

// DOM Elements
// ===================== FINDING THE PAGE'S PARTS =====================
// document.getElementById('name') finds the one element in the HTML that
// has id="name". Each one is stored in a constant so it can be used later
// without searching the page again.
// The card that flips:
const flashcard = document.getElementById('flashcard');
// Where the reference goes:
const frontText = document.getElementById('card-front-text');
// Where the verse goes:
const backText = document.getElementById('card-back-text');
// The left arrow button:
const prevBtn = document.getElementById('prev-btn');
// The right arrow button:
const nextBtn = document.getElementById('next-btn');
// The "Flip Card" button:
const flipBtn = document.getElementById('flip-btn');
// The thin progress bar:
const progressBar = document.getElementById('progress-bar');
// The "12 / 54" counter:
const progressText = document.getElementById('progress-text');


// Initialize
// ===================== STARTING UP: init() =====================
// init (short for "initialize", meaning "set up") runs once when the page
// opens. It works out which chapter to show, downloads its cards, and
// shows the first card (or the one you were on last time).
//
// "async" marks a function that has to wait for slow things, like
// downloading a file. Inside it, "await" means "pause here until this
// finishes, then continue", without freezing the rest of the page.
async function init() {
    // Get chapter from URL
    // A URL is a web address. The part after the "?" is the QUERY STRING,
    // extra information in the address. In "flashcards.html?ch=5",
    // "ch" is 5. URLSearchParams is a built-in tool for reading those values.
    const urlParams = new URLSearchParams(window.location.search);
    const chParam = urlParams.get('ch');
    // Only allow known deck names, so the URL can't point the page at other files
    // SECURITY: VALID_DECKS is a list of every deck that exists. If the
    // address asks for anything else (a mistake, or someone trying to trick
    // the page into loading a different file), it's ignored and Chapter 1
    // is shown.
    const VALID_DECKS = ['1', '2', '3intro', '3invit', '3less1', '3less2', '3less3', '3less4',
        '4', '5', '6', '7', '8', '9', '10', '11', '12', '13'];
    // "if" runs the code in { } only when the condition in ( ) is true.
    // "&&" means AND: both parts must be true. includes() checks whether
    // the list contains the value.
    if (chParam && VALID_DECKS.includes(chParam)) {
        currentChapter = chParam;
    }

    // Update Header
    // ---------- Put the chapter name in the page heading ----------
    // querySelector finds the first element matching a CSS-style selector.
    // 'h1 .highlight' means "the element with class highlight inside the <h1>".
    const headerTitle = document.querySelector('h1 .highlight');
    if (headerTitle) {
        // Chapter 3 links also pass a "title" in the address, like
        // "Chapter 3: Lesson 2". Use it if it's there.
        const titleParam = urlParams.get('title');
        if (titleParam) {
            // innerText sets an element's text. It always treats the value
            // as plain text, never as HTML, so it is safe to use with
            // anything typed into the address bar.
            headerTitle.innerText = titleParam;
        } else {
            // Otherwise ("else"), just show "Chapter" and the number.
            // The backticks ` ` make a TEMPLATE LITERAL: a string where
            // ${...} inserts a variable's value into the text.
            headerTitle.innerText = `Chapter ${currentChapter}`;
        }
    }

    // ---------- Download the deck's card file ----------
    // Build the file name, for example "flashcards_ch5.tsv".
    // TSV means Tab-Separated Values: a plain text file where each line is
    // one card, and a TAB character separates the reference from the verse.
    const tsvToLoad = `flashcards_ch${currentChapter}.tsv`;

    // "try { } catch { }" means: TRY to run this code, and if anything goes
    // wrong (an ERROR), jump to the "catch" part to handle it calmly
    // instead of crashing the page.
    try {
        // fetch() downloads a file from the website. The "?t=" plus the
        // current time makes every address unique, so the browser always
        // downloads a fresh copy and doesn't reuse an old saved one.
        const response = await fetch(`${tsvToLoad}?t=${new Date().getTime()}`);
        // If the download failed (for example the file wasn't found),
        // "throw" an error, which jumps straight to the catch part below.
        // The "!" means NOT, so !response.ok means "the response is not ok".
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        // Read the downloaded file as text, then turn it into cards.
        const text = await response.text();
        parseTSV(text);

        // ".length" is how many items are in a list. If there's at least
        // one card ("greater than 0"), show one.
        if (flashcards.length > 0) {
            // Start on the card the visitor was on last time (saved in localStorage)
            loadCard(getSavedCard());
        } else {
            frontText.innerText = `No flashcards found for Chapter ${currentChapter}.`;
        }
    } catch (error) {
        // Something went wrong: show a message on the card itself and
        // write details to the CONSOLE (a hidden message area for
        // developers, opened with F12 in most browsers).
        console.error('Error loading flashcards:', error);
        frontText.innerText = "Error loading flashcards.";
        backText.innerText = `Please ensure '${tsvToLoad}' is in the same directory and you are running a local server.`;
    }
}

// Parse TSV File
// ===================== TURNING THE FILE INTO CARDS: parseTSV() =====================
// To PARSE means to read raw text and pull out its meaning. This function
// takes the whole file as one long piece of text and turns it into the
// "flashcards" list, where each card is an object with a reference and a
// verse.
function parseTSV(text) {
    // split('\n') cuts the text into a list of lines. '\n' is the special
    // "new line" character at the end of every line.
    const lines = text.split('\n');
    // This is a CHAIN of steps, each working on the result of the last:
    //   .filter() keeps only the items that pass a test.
    //   .map() transforms every item into something new.
    // "line => ..." is an ARROW FUNCTION: a short way to write a small
    // function. It means "take a line, and do this with it".
    flashcards = lines
        // Step 1: drop blank lines. trim() removes spaces from both ends.
        .filter(line => line.trim().length > 0)
        // Step 2: turn each line into a card object.
        .map(line => {
            // Split by tab. We assume format: Reference \t Verse
            // ('\t' is the TAB character, so parts[0] is the reference and parts[1] the verse.)
            const parts = line.split('\t');
            if (parts.length >= 1) {
                return {
                    reference: parts[0].trim(),
                    // "condition ? A : B" means "if the condition is true use A, otherwise use B".
                    // So: if there is a verse, use it; if not, use empty text "".
                    verse: parts[1] ? parts[1].trim() : "" // Handle missing verse gracefully
                };
            }
            // "return" hands a value back. null means "nothing".
            return null;
        })
        // Step 3: drop anything empty. "!==" means "is not equal to".
        .filter(card => card !== null && card.reference.length > 0);

    // Note in the console how many cards were loaded (helpful when testing).
    console.log(`Loaded ${flashcards.length} flashcards.`);
}

// Load Card Data
// ===================== SHOWING A CARD: loadCard() =====================
// Shows the card at position "index" in the list. Every way of moving
// between cards (buttons, arrow keys, starting up) ends up here.
function loadCard(index) {
    // Safety check: ignore positions that don't exist.
    // "||" means OR: if EITHER part is true, stop here ("return").
    if (index < 0 || index >= flashcards.length) return;

    currentIndex = index;
    // Square brackets pick an item from a list by its position.
    const card = flashcards[currentIndex];

    // Reset flip state with animation
    // If the verse side is showing, flip back to the front first.
    if (isFlipped) {
        // classList.remove() takes a class off an element. Removing
        // "is-flipped" makes style.css spin the card back to the front.
        flashcard.classList.remove('is-flipped');
        isFlipped = false;

        // Wait for flip back before changing content for smoother feel
        // setTimeout runs some code after a delay, measured in
        // milliseconds (thousandths of a second): 300 = 0.3 seconds.
        // Without this you'd briefly see the NEXT card's verse while the
        // card was still turning.
        setTimeout(() => {
            updateCardContent(card);
        }, 300);
    } else {
        updateCardContent(card);
    }

    // Update the progress bar, then remember this card in localStorage.
    updateProgress();
    saveCard(currentIndex);
}

// --- localStorage: remember your place in each deck ---
// ===================== REMEMBERING YOUR PLACE (localStorage) =====================
// localStorage is a small storage space inside the visitor's own web
// browser. A website can save short pieces of text there, and they're
// still there after the page is refreshed or the browser is closed. Each
// item is saved under a name called a KEY, a bit like a labeled drawer.
//   localStorage.setItem(key, value)  saves a value under that key.
//   localStorage.getItem(key)         reads it back.
// The data stays on the visitor's own device; it's never sent anywhere.
//
// Each deck gets its own key, for example "pmg-progress-5" for Chapter 5.
// That way each chapter remembers its own spot separately.
function storageKey() {
    return `pmg-progress-${currentChapter}`;
}

// Save the number of the card being shown
// localStorage can only store text, so String() turns the number into text.
function saveCard(index) {
    try {
        localStorage.setItem(storageKey(), String(index));
    } catch (e) {
        // localStorage can be turned off (for example in some private windows); the site still works without it
    }
}

// Read the saved card number, or 0 (the first card) if there isn't a valid one
function getSavedCard() {
    try {
        // getItem gives back text (or null if nothing was saved).
        // parseInt turns that text back into a whole number; the 10 means
        // "read it as a normal base-10 number".
        const saved = parseInt(localStorage.getItem(storageKey()), 10);
        // Only use it if it's a real position in this deck (it could be
        // missing, or the deck might have fewer cards than before).
        if (saved >= 0 && saved < flashcards.length) {
            return saved;
        }
    } catch (e) {
        // Ignore and start from the first card
    }
    return 0;
}

// ===================== FILLING IN THE CARD'S TEXT: updateCardContent() =====================
// Puts the reference on the front of the card and the verse on the back.
function updateCardContent(card) {
    // card.reference means "the reference value inside the card object".
    frontText.innerText = card.reference;
    // Format verse: 
    // 1. Bold the very first verse number (at start of string)
    // 2. Insert <br> and bold subsequent verse numbers (preceded by a space)
    // Escape HTML first so card text can never inject markup or scripts
    //
    // SECURITY (escaping): the verse is shown using innerHTML (see below),
    // which treats text as HTML code. If a card's text ever contained HTML
    // code, it could change the page or run harmful scripts. So first,
    // every character that has a special meaning in HTML (& < > " ') is
    // replaced with a harmless code that just DISPLAYS that character.
    // This is called ESCAPING.
    //
    // replace(/.../g, '...') swaps text. The part between the slashes is a
    // REGULAR EXPRESSION (regex): a pattern that describes what text to
    // look for. The "g" at the end means "global": replace EVERY match,
    // not just the first.
    const safeVerse = card.verse
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#39;');
    // Now add formatting so each verse number is bold and each verse
    // starts on a new line. In these regex patterns:
    //   ^      means "the very start of the text"
    //   \d+    means "one or more digits" (a number like 23)
    //   \s     means "a space"
    //   ( )    groups a part so the replacement can reuse it as $1, $2, $3
    // <strong> is the HTML tag for bold text, and <br> is a line break.
    const formattedVerse = safeVerse
        // First number at the very start: just make it bold.
        .replace(/^(\d+)(\s)/, '<strong>$1</strong>$2')
        // Every later number with a space on both sides: start a new
        // paragraph (two line breaks) and make the number bold.
        .replace(/(\s)(\d+)(\s)/g, '<br><br><strong>$2</strong>$3');
    // innerHTML sets an element's content AS HTML, so the <strong> and
    // <br> tags take effect. It's safe here only because of the escaping
    // step above.
    backText.innerHTML = formattedVerse;
}

// ===================== UPDATING THE PROGRESS BAR: updateProgress() =====================
// Works out how far through the deck you are and updates the bar and the
// "12 / 54" counter. "+ 1" is needed because the list counts from 0, but
// people count from 1.
function updateProgress() {
    // The percentage: (card number / total cards) x 100. "*" means multiply.
    const progress = ((currentIndex + 1) / flashcards.length) * 100;
    // Set the CSS variable --progress on the bar; style.css uses it as the
    // width of the gold filled-in part.
    progressBar.style.setProperty('--progress', `${progress}%`);
    progressText.innerText = `${currentIndex + 1} / ${flashcards.length}`;
}

// Event Listeners
// ===================== ACTIONS: flipping and moving between cards =====================

// Flip the card over (or back).
function flipCard() {
    // "!" means NOT, so this switches true to false or false to true.
    isFlipped = !isFlipped;
    // classList.toggle adds the class if it's missing, or removes it if
    // it's there. style.css spins the card when "is-flipped" is present.
    flashcard.classList.toggle('is-flipped');
}

// Go to the next card. After the last card, wrap around to the first.
function nextCard() {
    let newIndex = currentIndex + 1;
    if (newIndex >= flashcards.length) newIndex = 0; // Loop to start
    loadCard(newIndex);
}

// Go to the previous card. Before the first card, wrap around to the last.
function prevCard() {
    let newIndex = currentIndex - 1;
    if (newIndex < 0) newIndex = flashcards.length - 1; // Loop to end
    loadCard(newIndex);
}

// ===================== CONNECTING THE BUTTONS (EVENT LISTENERS) =====================
// addEventListener('click', something) means "when this element is
// clicked, run that function".
// Clicking the card itself, or the Flip button, flips the card.
flashcard.addEventListener('click', flipCard);
flipBtn.addEventListener('click', flipCard);
// The arrow buttons. "e" is the EVENT object, with details about the click.
// stopPropagation() stops the click from also reaching the elements
// around the button.
nextBtn.addEventListener('click', (e) => {
    e.stopPropagation(); // Prevent card flip if button is inside card area (it's not, but good practice)
    nextCard();
});
prevBtn.addEventListener('click', (e) => {
    e.stopPropagation();
    prevCard();
});

// Keyboard Navigation
// ===================== KEYBOARD SHORTCUTS =====================
// "keydown" happens whenever a key is pressed anywhere on the page.
// e.key says which key it was. "===" checks whether two values are exactly equal.
//   Right arrow -> next card
//   Left arrow  -> previous card
//   Space or Enter -> flip the card
document.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowRight') nextCard();
    if (e.key === 'ArrowLeft') prevCard();
    if (e.key === ' ' || e.key === 'Enter') flipCard();
});

// Start
// ===================== GO! =====================
// Everything above only DEFINES functions and settings. This last line
// actually starts the page by calling init().
init();
