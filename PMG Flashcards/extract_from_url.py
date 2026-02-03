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


def extract_number_sequence(text: str, start_index: int) -> Optional[Tuple[str, int]]:
    """
    Starting right after the keyword, capture a scripture-like number sequence:
    - Skip spaces and simple punctuation.
    - Require at least one digit.
    - Then allow digits, spaces, colons, semicolons, commas, periods, and dashes (-, –, —)
      until something else (like a letter) appears.

    Returns (number_segment, end_index) or None if no valid number sequence.
    """
    # Work on the substring that starts right after the keyword
    tail = text[start_index:]

    # Regex explanation:
    #   \s*[:;,.\-–—]*\s*  -> optional spaces + punctuation (like :, ;, ., -)
    #   \d[\d\s:;,.\-–—]*  -> one digit, then any combo of digits/spaces/:;,. and dashes
    m = re.match(r"\s*[:;,.\-–—]*\s*\d[\d\s:;,.\-–—]*", tail)
    if not m:
        return None

    raw_segment = m.group(0)
    number_segment = raw_segment.strip()

    if not any(ch.isdigit() for ch in number_segment):
        return None

    end_index = start_index + len(raw_segment)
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

            result = extract_number_sequence(text, kw_end)
            if not result:
                continue

            number_segment, end_index = result

            extracted_value = text[kw_start:end_index].strip()

            # Simple context: some chars before and after
            context_radius = 40
            context_start = max(0, kw_start - context_radius)
            context_end = min(len(text), end_index + context_radius)
            context = text[context_start:context_end]

            matches.append(
                {
                    "keyword": m.group(0),
                    "number_part": number_segment,
                    "extracted_value": extracted_value,
                    "position": kw_start,
                    "url": url,
                    "context": context,
                }
            )

    return matches


def write_matches_to_csv(matches, output_path: str) -> None:
    # Sort matches by position in the source text so rows follow the order
    # they appear on the page, not the order of keywords.
    matches = sorted(matches, key=lambda m: m["position"])

    # Write only the extracted_value column
    with open(output_path, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["extracted_value"])
        for row in matches:
            writer.writerow([row["extracted_value"]])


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

