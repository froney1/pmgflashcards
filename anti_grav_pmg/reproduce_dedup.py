
import re

def is_reference_subset(subset_candidate, superset_reference):
    # Copy of the current implementation
    if subset_candidate in superset_reference:
        return True
        
    m_sub = re.match(r"^([^\d]+)(\d.*)$", subset_candidate)
    m_sup = re.match(r"^([^\d]+)(\d.*)$", superset_reference)
    
    if not m_sub or not m_sup:
        return False

    sub_book = m_sub.group(1).strip().lower()
    sup_book = m_sup.group(1).strip().lower()
    
    sub_nums = m_sub.group(2).strip()
    sup_nums = m_sup.group(2).strip()
    
    if sub_book != sup_book:
        print(f"Books mismatch: '{sub_book}' vs '{sup_book}'")
        return False
        
    if ":" in sub_nums and ":" in sup_nums:
        sub_chap, sub_verses = sub_nums.split(":", 1)
        sup_chap, sup_verses = sup_nums.split(":", 1)
        
        if sub_chap == sup_chap:
            print(f"Comparing verses: '{sub_verses}' inside '{sup_verses}'?")
            if sub_verses in sup_verses:
                return True
                
    return False

# Exact strings from user context (using copy-paste to ensure en-dashes are preserved)
# Note: Python source encoding is utf-8 by default in 3.x
superset = "Doctrine and Covenants 50:13–14, 17–22" # Using en-dashes
subset   = "Doctrine and Covenants 50:17–22"       # Using en-dashes

print(f"Testing subset: '{subset}'\n     in superset: '{superset}'")
result = is_reference_subset(subset, superset)
print(f"Result: {result}")

# Test with standard hyphens just in case
sup_h = superset.replace('–', '-')
sub_h = subset.replace('–', '-')
print(f"\nTesting subset (hyphens): '{sub_h}'\n     in superset (hyphens): '{sup_h}'")
result_h = is_reference_subset(sub_h, sup_h)
print(f"Result: {result_h}")
