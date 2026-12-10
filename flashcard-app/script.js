let currentChapter = 1;

let flashcards = [];
let currentIndex = 0;
let isFlipped = false;

// DOM Elements
const flashcard = document.getElementById('flashcard');
const frontText = document.getElementById('card-front-text');
const backText = document.getElementById('card-back-text');
const prevBtn = document.getElementById('prev-btn');
const nextBtn = document.getElementById('next-btn');
const flipBtn = document.getElementById('flip-btn');
const progressBar = document.getElementById('progress-bar');
const progressText = document.getElementById('progress-text');


// Initialize
async function init() {
    // Get chapter from URL
    const urlParams = new URLSearchParams(window.location.search);
    const chParam = urlParams.get('ch');
    // Only allow known deck names, so the URL can't point the page at other files
    const VALID_DECKS = ['1', '2', '3intro', '3invit', '3less1', '3less2', '3less3', '3less4',
        '4', '5', '6', '7', '8', '9', '10', '11', '12', '13'];
    if (chParam && VALID_DECKS.includes(chParam)) {
        currentChapter = chParam;
    }

    // Update Header
    const headerTitle = document.querySelector('h1 .highlight');
    if (headerTitle) {
        const titleParam = urlParams.get('title');
        if (titleParam) {
            headerTitle.innerText = titleParam;
        } else {
            headerTitle.innerText = `Chapter ${currentChapter}`;
        }
    }

    const tsvToLoad = `flashcards_ch${currentChapter}.tsv`;

    try {
        const response = await fetch(`${tsvToLoad}?t=${new Date().getTime()}`);
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        const text = await response.text();
        parseTSV(text);

        if (flashcards.length > 0) {
            // Start on the card the visitor was on last time (saved in localStorage)
            loadCard(getSavedCard());
        } else {
            frontText.innerText = `No flashcards found for Chapter ${currentChapter}.`;
        }
    } catch (error) {
        console.error('Error loading flashcards:', error);
        frontText.innerText = "Error loading flashcards.";
        backText.innerText = `Please ensure '${tsvToLoad}' is in the same directory and you are running a local server.`;
    }
}

// Parse TSV File
function parseTSV(text) {
    const lines = text.split('\n');
    flashcards = lines
        .filter(line => line.trim().length > 0)
        .map(line => {
            // Split by tab. We assume format: Reference \t Verse
            const parts = line.split('\t');
            if (parts.length >= 1) {
                return {
                    reference: parts[0].trim(),
                    verse: parts[1] ? parts[1].trim() : "" // Handle missing verse gracefully
                };
            }
            return null;
        })
        .filter(card => card !== null && card.reference.length > 0);

    console.log(`Loaded ${flashcards.length} flashcards.`);
}

// Load Card Data
function loadCard(index) {
    if (index < 0 || index >= flashcards.length) return;

    currentIndex = index;
    const card = flashcards[currentIndex];

    // Reset flip state with animation
    if (isFlipped) {
        flashcard.classList.remove('is-flipped');
        isFlipped = false;

        // Wait for flip back before changing content for smoother feel
        setTimeout(() => {
            updateCardContent(card);
        }, 300);
    } else {
        updateCardContent(card);
    }

    updateProgress();
    saveCard(currentIndex);
}

// --- localStorage: remember your place in each deck ---
// Each deck gets its own key, for example "pmg-progress-5" for Chapter 5.
function storageKey() {
    return `pmg-progress-${currentChapter}`;
}

// Save the number of the card being shown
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
        const saved = parseInt(localStorage.getItem(storageKey()), 10);
        if (saved >= 0 && saved < flashcards.length) {
            return saved;
        }
    } catch (e) {
        // Ignore and start from the first card
    }
    return 0;
}

function updateCardContent(card) {
    frontText.innerText = card.reference;
    // Format verse: 
    // 1. Bold the very first verse number (at start of string)
    // 2. Insert <br> and bold subsequent verse numbers (preceded by a space)
    // Escape HTML first so card text can never inject markup or scripts
    const safeVerse = card.verse
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#39;');
    const formattedVerse = safeVerse
        .replace(/^(\d+)(\s)/, '<strong>$1</strong>$2')
        .replace(/(\s)(\d+)(\s)/g, '<br><br><strong>$2</strong>$3');
    backText.innerHTML = formattedVerse;
}

function updateProgress() {
    const progress = ((currentIndex + 1) / flashcards.length) * 100;
    progressBar.style.setProperty('--progress', `${progress}%`);
    progressText.innerText = `${currentIndex + 1} / ${flashcards.length}`;
}

// Event Listeners
function flipCard() {
    isFlipped = !isFlipped;
    flashcard.classList.toggle('is-flipped');
}

function nextCard() {
    let newIndex = currentIndex + 1;
    if (newIndex >= flashcards.length) newIndex = 0; // Loop to start
    loadCard(newIndex);
}

function prevCard() {
    let newIndex = currentIndex - 1;
    if (newIndex < 0) newIndex = flashcards.length - 1; // Loop to end
    loadCard(newIndex);
}

flashcard.addEventListener('click', flipCard);
flipBtn.addEventListener('click', flipCard);
nextBtn.addEventListener('click', (e) => {
    e.stopPropagation(); // Prevent card flip if button is inside card area (it's not, but good practice)
    nextCard();
});
prevBtn.addEventListener('click', (e) => {
    e.stopPropagation();
    prevCard();
});

// Keyboard Navigation
document.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowRight') nextCard();
    if (e.key === 'ArrowLeft') prevCard();
    if (e.key === ' ' || e.key === 'Enter') flipCard();
});

// Start
init();
