const tsvFile = 'flashcards_ch1.tsv';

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
    try {
        const response = await fetch(`${tsvFile}?t=${new Date().getTime()}`);
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        const text = await response.text();
        parseTSV(text);

        if (flashcards.length > 0) {
            loadCard(0);
        } else {
            frontText.innerText = "No flashcards found.";
        }
    } catch (error) {
        console.error('Error loading flashcards:', error);
        frontText.innerText = "Error loading flashcards.";
        backText.innerText = "Please ensure 'flashcards_ch1.tsv' is in the same directory and you are running a local server.";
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
}

function updateCardContent(card) {
    frontText.innerText = card.reference;
    backText.innerText = card.verse;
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
