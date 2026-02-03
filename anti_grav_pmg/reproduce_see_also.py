import re

TEXT = "Doctrine and Covenants 42:14; see also 50:13–14, 17–22"
KEYWORDS = ["2 Nephi"]
START_INDEX = 22 # After "Doctrine and Covenants"

def extract_number_sequence(text, start_index, keywords=None):
    # FULL COPY OF THE NEW FUNCTION FROM extract_from_url.py
    tail = text[start_index:]

    # Initial capture
    m = re.match(r"\s*[:;,.\-–—]*\s*\d[\d\s:;,.\-–—]*", tail)
    if not m:
        return None

    current_segment = m.group(0)
    total_segment = current_segment
    end_pos = start_index + len(current_segment)
    
    # Loop to check for extensions (connector phrases + more numbers)
    while True:
        remainder = text[end_pos:]
        
        # Check for connector phrases
        connector_match = re.match(r"\s*[:;,.]*\s*(see also|see|and|or)\s+", remainder, re.IGNORECASE)
        
        if not connector_match:
            break
            
        connector_len = len(connector_match.group(0))
        after_connector = remainder[connector_len:]
        
        next_number_match = re.match(r"\s*\d[\d\s:;,.\-–—]*", after_connector)
        
        if next_number_match:
            raw_next_num = next_number_match.group(0)
            
            # Check if likely a new book start
            temp_segment = raw_next_num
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
                break
                
            total_segment += remainder[:connector_len] + raw_next_num
            end_pos += connector_len + len(raw_next_num)
            
        else:
            break

    raw_segment = total_segment
    
    # Check if segment ends with trailing digit for numbered book
    trailing_match = re.search(r'\s+(\d)\s*$', raw_segment)
    if trailing_match and keywords:
        trailing_digit = trailing_match.group(1)
        digit_start_in_text = start_index + trailing_match.start(1)
        
        potential_book_text = text[digit_start_in_text:digit_start_in_text + 50]
        
        for kw in keywords:
            if kw and kw[0].isdigit():
                parts = kw.split()
                keyword_pattern = r"^\s*" + r"\s+".join(re.escape(p) for p in parts)
                if re.match(keyword_pattern, potential_book_text, re.IGNORECASE):
                    raw_segment = raw_segment[:trailing_match.start()]
                    end_pos = start_index + len(raw_segment)
                    break
    
    number_segment = raw_segment.strip()
    return number_segment

print(f"Input: '{TEXT}'")
extracted = extract_number_sequence(TEXT, START_INDEX, KEYWORDS)
print(f"Extracted: '{extracted}'")

# Simulate splitting/cleaning logic
parts = extracted.split(';')
print("Parts after split and clean:")
for part in parts:
    clean_part = part.strip().strip(' ;:,.-–—')
    while True:
        match_prefix = re.match(r"^(see also|see|and|or)\b\s*", clean_part, re.IGNORECASE)
        if match_prefix:
            clean_part = clean_part[len(match_prefix.group(0)):]
            clean_part = clean_part.strip().strip(' ;:,.-–—')
        else:
            break
    print(f"  Final: '{clean_part}'")
