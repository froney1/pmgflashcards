import re
import time
from typing import Optional, Tuple, List

import requests
from bs4 import BeautifulSoup


# Book name to URL slug mapping for LDS.org
BOOK_TO_SLUG = {
    # Book of Mormon
    "1 Nephi": "bofm/1-ne",
    "2 Nephi": "bofm/2-ne",
    "Jacob": "bofm/jacob",
    "Enos": "bofm/enos",
    "Jarom": "bofm/jarom",
    "Omni": "bofm/omni",
    "Words of Mormon": "bofm/w-of-m",
    "Mosiah": "bofm/mosiah",
    "Alma": "bofm/alma",
    "Helaman": "bofm/hel",
    "3 Nephi": "bofm/3-ne",
    "4 Nephi": "bofm/4-ne",
    "Mormon": "bofm/morm",
    "Ether": "bofm/ether",
    "Moroni": "bofm/moro",
    
    # Doctrine and Covenants
    "Doctrine and Covenants": "dc-testament/dc",
    
    # Pearl of Great Price
    "Moses": "pgp/moses",
    "Abraham": "pgp/abr",
    "Joseph Smith—Matthew": "pgp/js-m",
    "Joseph Smith—History": "pgp/js-h",
    "Articles of Faith": "pgp/a-of-f",
    
    # Bible - Old Testament
    "Genesis": "ot/gen",
    "Exodus": "ot/ex",
    "Leviticus": "ot/lev",
    "Numbers": "ot/num",
    "Deuteronomy": "ot/deut",
    "Joshua": "ot/josh",
    "Judges": "ot/judg",
    "Ruth": "ot/ruth",
    "1 Samuel": "ot/1-sam",
    "2 Samuel": "ot/2-sam",
    "1 Kings": "ot/1-kgs",
    "2 Kings": "ot/2-kgs",
    "1 Chronicles": "ot/1-chr",
    "2 Chronicles": "ot/2-chr",
    "Ezra": "ot/ezra",
    "Nehemiah": "ot/neh",
    "Esther": "ot/esth",
    "Job": "ot/job",
    "Psalms": "ot/ps",
    "Proverbs": "ot/prov",
    "Ecclesiastes": "ot/eccl",
    "Song of Solomon": "ot/song",
    "Isaiah": "ot/isa",
    "Jeremiah": "ot/jer",
    "Lamentations": "ot/lam",
    "Ezekiel": "ot/ezek",
    "Daniel": "ot/dan",
    "Hosea": "ot/hosea",
    "Joel": "ot/joel",
    "Amos": "ot/amos",
    "Obadiah": "ot/obad",
    "Jonah": "ot/jonah",
    "Micah": "ot/micah",
    "Nahum": "ot/nahum",
    "Habakkuk": "ot/hab",
    "Zephaniah": "ot/zeph",
    "Haggai": "ot/hag",
    "Zechariah": "ot/zech",
    "Malachi": "ot/mal",
    
    # Bible - New Testament
    "Matthew": "nt/matt",
    "Mark": "nt/mark",
    "Luke": "nt/luke",
    "John": "nt/john",
    "Acts": "nt/acts",
    "Romans": "nt/rom",
    "1 Corinthians": "nt/1-cor",
    "2 Corinthians": "nt/2-cor",
    "Galatians": "nt/gal",
    "Ephesians": "nt/eph",
    "Philippians": "nt/philip",
    "Colossians": "nt/col",
    "1 Thessalonians": "nt/1-thes",
    "2 Thessalonians": "nt/2-thes",
    "1 Timothy": "nt/1-tim",
    "2 Timothy": "nt/2-tim",
    "Titus": "nt/titus",
    "Philemon": "nt/philem",
    "Hebrews": "nt/heb",
    "James": "nt/james",
    "1 Peter": "nt/1-pet",
    "2 Peter": "nt/2-pet",
    "1 John": "nt/1-jn",
    "2 John": "nt/2-jn",
    "3 John": "nt/3-jn",
    "Jude": "nt/jude",
    "Revelation": "nt/rev",
}


def parse_reference(ref: str) -> Tuple[Optional[str], Optional[int], Optional[List[int]], bool]:
    """
    Parse a scripture reference.
    
    Returns:
        (book_name, chapter, verse_numbers, has_verses)
        - book_name: Name of the book (e.g., "1 Nephi")
        - chapter: Chapter number
        - verse_numbers: List of verse numbers to fetch (None if chapter-only)
        - has_verses: True if reference contains verse numbers, False if chapter-only
    
    Examples:
        "Doctrine and Covenants 59:23" -> ("Doctrine and Covenants", 59, [23], True)
        "1 Nephi 10:17-19" -> ("1 Nephi", 10, [17, 18, 19], True)
        "1 Nephi 8" -> ("1 Nephi", 8, None, False)
        "Doctrine and Covenants 20:77, 79" -> ("Doctrine and Covenants", 20, [77, 79], True)
    """
    ref = ref.strip()
    if not ref:
        return None, None, None, False
    
    # Try to match book names (longest first to handle "1 Nephi" before "Nephi")
    book_name = None
    book_slug = None
    remaining = ref
    
    # Sort by length descending to match longer names first
    sorted_books = sorted(BOOK_TO_SLUG.keys(), key=len, reverse=True)
    
    for book in sorted_books:
        if ref.startswith(book):
            book_name = book
            book_slug = BOOK_TO_SLUG[book]
            remaining = ref[len(book):].strip()
            break
    
    if not book_name:
        return None, None, None, False
    
    # Parse chapter and verses
    # Pattern: chapter[:verse_numbers]
    # verse_numbers can be: single number, range (1-5), multiple (1, 3, 5), or combination
    
    # Check if there's a colon (indicates verses)
    if ':' in remaining:
        # Has verses
        parts = remaining.split(':', 1)
        try:
            chapter = int(parts[0].strip())
        except ValueError:
            return None, None, None, False
        
        verse_part = parts[1].strip()
        verse_numbers = parse_verse_numbers(verse_part)
        
        return book_name, chapter, verse_numbers, True
    else:
        # Chapter only or chapter range
        # Check if it's a range like "21-30"
        if '-' in remaining:
            # Chapter range - treat as chapter-only (don't fetch)
            parts = remaining.split('-', 1)
            try:
                chapter = int(parts[0].strip())
            except ValueError:
                return None, None, None, False
            return book_name, chapter, None, False
        else:
            # Single chapter
            try:
                chapter = int(remaining.strip())
            except ValueError:
                return None, None, None, False
            return book_name, chapter, None, False


def parse_verse_numbers(verse_part: str) -> List[int]:
    """
    Parse verse numbers from a string like "17-19", "77, 79", "8-10, 13", etc.
    
    Returns a list of verse numbers.
    """
    verse_numbers = []
    
    # Split by comma first
    parts = [p.strip() for p in verse_part.split(',')]
    
    for part in parts:
        if '-' in part:
            # Range like "17-19"
            range_parts = part.split('-', 1)
            try:
                start = int(range_parts[0].strip())
                end = int(range_parts[1].strip())
                verse_numbers.extend(range(start, end + 1))
            except (ValueError, IndexError):
                continue
        else:
            # Single number
            try:
                verse_numbers.append(int(part.strip()))
            except ValueError:
                continue
    
    return sorted(set(verse_numbers))  # Remove duplicates and sort


def build_scripture_url(book_name: str, chapter: int) -> Optional[str]:
    """
    Build the URL for a scripture chapter on LDS.org.
    
    Returns None if book is not found in mapping.
    """
    if book_name not in BOOK_TO_SLUG:
        return None
    
    slug = BOOK_TO_SLUG[book_name]
    url = f"https://www.churchofjesuschrist.org/study/scriptures/{slug}/{chapter}?lang=eng"
    return url


def fetch_verse_text(book_name: str, chapter: int, verse_numbers: List[int]) -> str:
    """
    Fetch verse text from LDS.org for the given reference.
    
    Returns the combined text of all requested verses, or empty string on error.
    """
    url = build_scripture_url(book_name, chapter)
    if not url:
        return ""
    
    try:
        response = requests.get(url, timeout=20)
        response.raise_for_status()
        
        # Parse HTML
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # LDS.org uses <p class="verse" id="p{verse_number}"> for verses
        # Example: <p class="verse" id="p23">23 But learn that he who doeth...</p>
        verses = {}
        
        # Find all verse elements by class and id pattern
        verse_elements = soup.find_all('p', class_='verse', id=re.compile(r'^p\d+$'))
        
        for elem in verse_elements:
            # Extract verse number from id (e.g., "p23" -> 23)
            verse_id = elem.get('id', '')
            id_match = re.match(r'^p(\d+)$', verse_id)
            
            if id_match:
                try:
                    verse_num = int(id_match.group(1))
                    
                    if verse_num in verse_numbers:
                        # Get the full text including verse number
                        text = elem.get_text().strip()
                        if text:
                            verses[verse_num] = text
                except ValueError:
                    continue
        
        # If we didn't find verses using the standard method, try fallback
        if not verses:
            # Fallback: search for verse numbers in text content
            page_text = soup.get_text()
            
            for verse_num in verse_numbers:
                # Look for pattern like "23 But learn..." or "23. But learn..."
                # Match verse number followed by text until next verse number or end
                pattern = rf'\b{verse_num}\s*[\.:]?\s+([^0-9]+?)(?=\s+\d+\s*[\.:]|\s*$)'
                match = re.search(pattern, page_text)
                if match:
                    verse_text = match.group(1).strip()
                    # Clean up - remove extra whitespace
                    verse_text = re.sub(r'\s+', ' ', verse_text)
                    if verse_text:
                        # Include verse number in the text
                        verses[verse_num] = f"{verse_num} {verse_text}"
        
        # Combine verses in order with verse numbers
        if verses:
            verse_texts = []
            for vnum in sorted(verse_numbers):
                if vnum in verses:
                    verse_text = verses[vnum]
                    # Ensure verse number is at the start (in case it was removed)
                    if not re.match(r'^\d+', verse_text):
                        verse_text = f"{vnum} {verse_text}"
                    verse_texts.append(verse_text)
            
            if verse_texts:
                # Join with space, keeping verse numbers visible
                return ' '.join(verse_texts)
        
        return ""
    
    except requests.RequestException as e:
        print(f"Error fetching {book_name} {chapter}: {e}")
        return ""
    except Exception as e:
        print(f"Error parsing {book_name} {chapter}: {e}")
        return ""


def process_references(input_file: str, output_file: str, delay: float = 1.5) -> None:
    """
    Process scripture references from input file and create TSV flashcard file.
    
    Args:
        input_file: Path to input text file with references
        output_file: Path to output TSV file
        delay: Delay in seconds between requests (default 1.5)
    """
    flashcards = []
    
    with open(input_file, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            
            # Skip empty lines
            if not line:
                continue
            
            # Check if it's a header (starts with "+")
            if line.startswith('+'):
                flashcards.append((line, ''))
                continue
            
            # Parse the reference
            book_name, chapter, verse_numbers, has_verses = parse_reference(line)
            
            if not book_name or not chapter:
                # Couldn't parse - include as flashcard with empty verse text
                print(f"Warning: Could not parse reference on line {line_num}: {line}")
                flashcards.append((line, ''))
                continue
            
            if not has_verses:
                # Chapter-only reference - show message instead of verse text
                flashcards.append((line, 'Reference is too long. View in Gospel Library.'))
                continue
            
            # Has verses - fetch them
            print(f"Fetching: {line}...")
            verse_text = fetch_verse_text(book_name, chapter, verse_numbers)
            
            if not verse_text:
                print(f"Warning: Could not fetch verse text for: {line}")
                flashcards.append((line, ''))
            else:
                flashcards.append((line, verse_text))
            
            # Rate limiting
            time.sleep(delay)
    
    # Write TSV file (tab-separated, no header)
    with open(output_file, 'w', encoding='utf-8') as f:
        for reference, verse_text in flashcards:
            # Use tab as separator
            f.write(f"{reference}\t{verse_text}\n")
    
    print(f"\nDone! Created {len(flashcards)} flashcards in {output_file}")


def main():
    """Main entry point."""
    input_file = "ch3less3_ref.csv"
    output_file = "flashcards_ch3less3.tsv"
    
    print(f"Reading references from: {input_file}")
    print(f"Output file: {output_file}")
    print(f"Rate limiting: 1.5 seconds between requests\n")
    
    process_references(input_file, output_file)


if __name__ == "__main__":
    main()
