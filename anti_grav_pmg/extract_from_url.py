import argparse
import csv
import re
import unicodedata
from typing import List, Tuple, Optional

import requests
from bs4 import BeautifulSoup


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Extract keyword + number sequences from a web page into a CSV file."
    )
    parser.add_argument(
        "--url",
        required=True,
        help="URL of the page to scan.",
    )
    parser.add_argument(
        "--keywords-file",
        required=False,
        help="Path to a text file containing keywords (one per line).",
    )
    parser.add_argument(
        "--keywords",
        nargs="+",
        help="Keywords/phrases to search for (in addition to any from --keywords-file).",
    )
    parser.add_argument(
        "--output",
        default="matches.csv",
        help="Path to output CSV file (default: matches.csv).",
    )
    return parser.parse_args()


def load_keywords(path: str) -> List[str]:
    """Load keywords (one per line), ignoring blank lines."""
    keywords: List[str] = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            kw = line.strip()
            if kw:
                keywords.append(kw)
    return keywords


def fetch_page_text(url: str) -> str:
    """Fetch the page and return visible text."""
    resp = requests.get(url, timeout=20)
    resp.raise_for_status()

    # Force correct decoding (prevents Â / â mojibake)
    html = resp.content.decode("utf-8", errors="replace")

    soup = BeautifulSoup(html, "html.parser")

    # Remove script and style elements
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()

    text = soup.get_text(separator=" ", strip=True)

    # Normalize spaces (including non-breaking space)
    text = text.replace("\u00A0", " ")
    text = re.sub(r"\s+", " ", text)
    return text


SKIP_AFTER_KEYWORD_CHARS = set(" \t\r\n:-=—–")


def extract_number_sequence(text: str, start_index: int, keywords: List[str] = None) -> Optional[Tuple[str, int]]:
    """
    Starting right after the keyword, capture a scripture-like number sequence:
    - Skip spaces and simple punctuation.
    - Require at least one digit.
    - Then allow digits, spaces, colons, semicolons, commas, periods, and dashes (-, –, —)
      until something else (like a letter) appears.
    - Stop before a space + single digit that is part of a numbered book keyword (e.g., "2 Nephi").

    Returns (number_segment, end_index) or None if no valid number sequence.
    """
    # Work on the substring that starts right after the keyword
    tail = text[start_index:]

    # Initial capture
    # Regex explanation:
    #   \s*[:;,.\-–—]*\s*  -> optional spaces + punctuation (like :, ;, ., -)
    #   \d[\d\s:;,.\-–—]*  -> one digit, then any combo of digits/spaces/:;,. and dashes
    m = re.match(r"\s*[:;,.\-–—]*\s*\d[\d\s:;,.\-–—]*", tail)
    if not m:
        return None

    current_segment = m.group(0)
    total_segment = current_segment
    end_pos = start_index + len(current_segment)
    
    # Loop to check for extensions (connector phrases + more numbers)
    while True:
        # Look ahead from current end_pos
        remainder = text[end_pos:]
        
        # Check for connector phrases: "; see also ", "; see ", "; ", " and ", " or "
        # We need to be careful not to match just " " if it's not a connector
        # Regex: optional punctuation, then specific words, then optional punctuation
        connector_match = re.match(r"\s*[:;,.]*\s*(see also|see|and|or)\s+", remainder, re.IGNORECASE)
        
        if not connector_match:
            # Also check for simple semicolon/comma continuation if not covered by main regex (though main regex usually eats punctuation)
            # But main regex usually stops at letters.
            break
            
        # Found a connector. Now check if it's followed by a DIGIT (continuation of same book)
        connector_len = len(connector_match.group(0))
        after_connector = remainder[connector_len:]
        
        # Does a number sequence follow?
        # We assume the same book if it starts with a number.
        # If it starts with a letter, it's likely a new book (handled by main loop).
        next_number_match = re.match(r"\s*\d[\d\s:;,.\-–—]*", after_connector)
        
        if next_number_match:
            # Identify if this next number is actually a numbered book (like "2 Nephi")
            # We use the same logic as before to check the end of this new segment
            raw_next_num = next_number_match.group(0)
            
            # We need to tentatively append this to our total segment and check the VERY END
            # Actually, simpler: just checks if this specific number segment looks like a book start
            
            # Check if 'raw_next_num' itself ends in a way that suggests a book follows
            # But 'raw_next_num' might just be " 50:13-14".
            
            # Let's verify we haven't hit a new book.
            # If the connector was "and" and followed by "2", is it "and 2" (verse 2) or "and 2 Nephi"?
            
            # Check the end of this new candidate segment matches our "book start" logic
            temp_segment = raw_next_num
            # Logic to trim trailing digit from this sub-segment if it looks like a book
            sub_end_pos = end_pos + connector_len + len(temp_segment)
            
            trailing_s_match = re.search(r'\s+(\d)\s*$', temp_segment)
            is_book_start = False
            
            if trailing_s_match and keywords:
                tr_digit = trailing_s_match.group(1)
                d_start = sub_end_pos - len(temp_segment) + trailing_s_match.start(1)
                
                potential_book = text[d_start:d_start+50]
                for kw in keywords:
                    if kw and kw[0].isdigit():
                        parts = kw.split()
                        kp = r"^\s*" + r"\s+".join(re.escape(p) for p in parts)
                        if re.match(kp, potential_book, re.IGNORECASE):
                            is_book_start = True
                            break
            
            if is_book_start:
                # If the connector led to a new book, we STOP.
                # E.g. "...verse 5; and 2 Nephi..." -> Stop before "and" ?? 
                # Or stop after "and"? Usually "and" implies connection.
                # If it's a new book "2 Nephi", then "and" is just a conjunction between separate references.
                # The extraction should probably STOP before the connector if the connector leads to a new book.
                break
                
            # It's a valid continuation!
            # Append connector + number
            total_segment += remainder[:connector_len] + raw_next_num
            end_pos += connector_len + len(raw_next_num)
            
        else:
            # Connector not followed by number -> stop
            break

    # Now apply the trailing digit check to the FINAL total_segment
    # (The loop above checks it for the *continuation*, but we still need final validation)
    raw_segment = total_segment
    
    # Check if the segment ends with " <digit>" which could be a numbered book (like "2 Nephi")
    # Only trim if the digit + following text matches a known keyword
    trailing_match = re.search(r'\s+(\d)\s*$', raw_segment)
    if trailing_match and keywords:
        trailing_digit = trailing_match.group(1)
        # Use start(1) to get the exact start position of the digit within the segment
        digit_start_in_text = start_index + trailing_match.start(1)
        
        # Get text starting from the trailing digit
        potential_book_text = text[digit_start_in_text:digit_start_in_text + 50]  # Look ahead up to 50 chars
        
        # Check if this starts with any numbered book keyword (case-insensitive)
        for kw in keywords:
            # Only check keywords that start with a digit (numbered books)
            if kw and kw[0].isdigit():
                # Build pattern to match the keyword at start of potential_book_text
                parts = kw.split()
                keyword_pattern = r"^\s*" + r"\s+".join(re.escape(p) for p in parts)
                if re.match(keyword_pattern, potential_book_text, re.IGNORECASE):
                    # This trailing digit is part of a numbered book - trim it
                    raw_segment = raw_segment[:trailing_match.start()]
                    end_pos = start_index + len(raw_segment)
                    break
    
    number_segment = raw_segment.strip()

    if not any(ch.isdigit() for ch in number_segment):
        return None

    end_index = end_pos
    return number_segment, end_index


def find_keyword_number_matches(text: str, keywords: List[str], url: str) -> List[dict]:
    """
    For each keyword, find occurrences where it is followed by a number sequence.
    Returns list of dicts suitable for CSV writing.
    """
    matches: List[dict] = []

    for keyword in keywords:
        # Case-insensitive search for the keyword.
        # Normalize whitespace in the keyword so that e.g. "2 Nephi" will also
        # match "2 Nephi" (with a non-breaking space) or multiple spaces.
        parts = keyword.split()
        if not parts:
            continue
        # Join parts with \s+ so any whitespace runs between them in the text.
        keyword_pattern = r"\s+".join(re.escape(p) for p in parts)
        pattern = re.compile(keyword_pattern, re.IGNORECASE)

        for m in pattern.finditer(text):
            kw_start = m.start()
            kw_end = m.end()

            result = extract_number_sequence(text, kw_end, keywords)
            if not result:
                continue

            number_segment, end_index = result

            # Simple context: some chars before and after
            context_radius = 40
            context_start = max(0, kw_start - context_radius)
            context_end = min(len(text), end_index + context_radius)
            context = text[context_start:context_end]

            # Split by semicolon (if any) and handle each part
            # This handles "Alma 17:2-3 ; 26:21-22" -> "Alma 17:2-3" and "Alma 26:21-22"
            parts = number_segment.split(';')
            for i, part in enumerate(parts):
                # Clean punctuation/whitespace from ends
                clean_part = part.strip().strip(' ;:,.-–—')
                
                # Remove LEADING "see also", "see", "and", "or"
                while True:
                    match_prefix = re.match(r"^(see also|see|and|or)\b\s*", clean_part, re.IGNORECASE)
                    if match_prefix:
                        clean_part = clean_part[len(match_prefix.group(0)):]
                        clean_part = clean_part.strip().strip(' ;:,.-–—')
                    else:
                        break

                # Remove TRAILING "see also", "see", "and", "or"
                while True:
                    match_suffix = re.search(r"\s*\b(see also|see|and|or)$", clean_part, re.IGNORECASE)
                    if match_suffix:
                        clean_part = clean_part[:match_suffix.start()]
                        clean_part = clean_part.strip().strip(' ;:,.-–—')
                    else:
                        break

                if not clean_part:
                    continue
                
                # Reconstruct standardized reference: "Book Chapter:Verse"
                value_str = f"{m.group(0)} {clean_part}"
                
                # Normalize dashes to simple hyphens
                value_str = value_str.replace('–', '-').replace('—', '-')
                
                matches.append(
                    {
                        "keyword": m.group(0),
                        "number_part": clean_part,
                        "extracted_value": value_str,
                        "position": kw_start + (0.01 * i),  # Maintain relative order
                        "url": url,
                        "context": context,
                    }
                )

    return matches


def is_reference_subset(subset_candidate: str, superset_reference: str) -> bool:
    """
    Checks if subset_candidate is effectively covered by superset_reference.
    Assumes references are "Book Chapter:Verses" or "Book Chapter:Verses, Verses".
    """
    # Normalize dashes and spaces for comparison
    def normalize(s):
        s = s.replace('–', '-').replace('—', '-')
        return re.sub(r'\s+', ' ', s).strip()

    sub_norm = normalize(subset_candidate)
    sup_norm = normalize(superset_reference)

    # 1. Check strict equality (catch exact duplicates)
    if sub_norm == sup_norm:
        return True
        
    # 2. Parse Book
    # Split by the first digit to separate "Book Name" from "Chapter:Verses"
    m_sub = re.match(r"^([^\d]+)(\d.*)$", sub_norm)
    m_sup = re.match(r"^([^\d]+)(\d.*)$", sup_norm)
    
    if not m_sub or not m_sup:
        return False

    sub_book = m_sub.group(1).strip().lower()
    sup_book = m_sup.group(1).strip().lower()
    
    sub_nums = m_sub.group(2).strip()
    sup_nums = m_sup.group(2).strip()
    
    # Books must match
    if sub_book != sup_book:
        return False
        
    # Now check numbers.
    # Try stripping the chapter from Subset if Superset starts with same chapter.
    if ":" in sub_nums and ":" in sup_nums:
        sub_chap, sub_verses = sub_nums.split(":", 1)
        sup_chap, sup_verses = sup_nums.split(":", 1)
        
        if sub_chap == sup_chap:
            # Same chapter. Now check if sub_verses are in sup_verses.
            # Example: sup="13-14, 17-22", sub="17-22"
            if sub_verses in sup_verses:
                return True
                
    return False


def write_matches_to_csv(matches, output_path: str) -> None:
    # Sort matches by position in the source text so rows follow the order
    # they appear on the page, not the order of keywords.
    matches = sorted(matches, key=lambda m: m["position"])

    # Write extracted values directly to file (no quotes, no escaping)
    # Deduplicate: ensure each unique reference is written only once, 
    # AND filter out references that are subsets of earlier ones.
    written_values = []
    
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        for row in matches:
            val = row["extracted_value"]
            
            # Check if this val is a subset of any already written val
            is_subset = False
            for existing in written_values:
                if is_reference_subset(val, existing):
                    is_subset = True
                    break
            
            if not is_subset:
                f.write(val + "\n")
                written_values.append(val)


def main() -> None:
    args = parse_args()

    all_keywords = []

    # Load from file if provided
    if args.keywords_file:
        print(f"Loading keywords from {args.keywords_file}...")
        try:
            file_keywords = load_keywords(args.keywords_file)
        except FileNotFoundError:
            print(f"Keyword file not found: {args.keywords_file}")
            return
        all_keywords.extend(file_keywords)

    # Add any keywords passed directly on the command line
    if args.keywords:
        all_keywords.extend(args.keywords)

    if not all_keywords:
        print("No keywords provided. Use --keywords and/or --keywords-file.")
        return

    print(f"Fetching page text from {args.url}...")
    try:
        text = fetch_page_text(args.url)
    except requests.RequestException as e:
        print(f"Failed to fetch URL: {e}")
        return

    print("Searching for keyword + number sequences...")
    matches = find_keyword_number_matches(text, all_keywords, args.url)

    print(f"Found {len(matches)} matches. Writing to CSV: {args.output}")
    write_matches_to_csv(matches, args.output)
    print("Done.")


if __name__ == "__main__":
    main()


