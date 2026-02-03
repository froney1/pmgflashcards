import re

TEXT = "John 5:39 ; 2 Nephi 32:3"
KEYWORD = "John"
START_INDEX = 0

def extract_number_sequence_fixed(text, start_index, keywords=None):
    # This is a copy of the function with the proposed fix
    tail = text[start_index:]
    m = re.match(r"\s*[:;,.\-–—]*\s*\d[\d\s:;,.\-–—]*", tail)
    if not m:
        return None

    raw_segment = m.group(0)
    end_pos = start_index + len(raw_segment)
    
    # Check if the segment ends with " <digit>" which could be a numbered book (like "2 Nephi")
    # Only trim if the digit + following text matches a known keyword
    trailing_match = re.search(r'\s+(\d)\s*$', raw_segment)
    if trailing_match and keywords:
        trailing_digit = trailing_match.group(1)
        
        # --- FIX: Use start(1) to find the digit's position ---
        digit_start_in_segment = trailing_match.start(1)
        digit_start_in_text = start_index + digit_start_in_segment
        # --- END FIX ---
        
        # Get text starting from the trailing digit
        potential_book_text = text[digit_start_in_text:digit_start_in_text + 50]  # Look ahead up to 50 chars
        print(f"Checking text: '{potential_book_text}'")
        
        # Check if this starts with any numbered book keyword (case-insensitive)
        for kw in keywords:
            # Only check keywords that start with a digit (numbered books)
            if kw and kw[0].isdigit():
                # Build pattern to match the keyword at start of potential_book_text
                parts = kw.split()
                keyword_pattern = r"^\s*" + r"\s+".join(re.escape(p) for p in parts)
                if re.match(keyword_pattern, potential_book_text, re.IGNORECASE):
                    # This trailing digit is part of a numbered book - trim it
                    # Trim up to the start of the whitespace before the digit
                    trim_pos = trailing_match.start()
                    raw_segment = raw_segment[:trim_pos]
                    end_pos = start_index + len(raw_segment)
                    print(f"Matched keyword '{kw}'! Trimmed segment to: '{raw_segment}'")
                    break
    
    number_segment = raw_segment.strip()
    return number_segment

KEYWORDS = ["2 Nephi"]
match = re.search(KEYWORD, TEXT)
if match:
    result = extract_number_sequence_fixed(TEXT, match.end(), KEYWORDS)
    print(f"Result: '{result}'")
