import os
import re
import fitz

_PDF_PATH_CACHE = {}
_PAGE_LOOKUP_CACHE = {}

def find_pdf_file(filename: str):
    """Locate PDF in data/PDF or backend/data/PDF recursively with caching."""
    if not filename:
        return None, None
        
    clean_key = os.path.basename(filename).lower()
    if not clean_key.endswith(".pdf"):
        clean_key += ".pdf"
        
    if clean_key in _PDF_PATH_CACHE:
        return _PDF_PATH_CACHE[clean_key]
        
    pdf_dirs = ["data/PDF", "backend/data/PDF", "../data/PDF"]
    for base_dir in pdf_dirs:
        if os.path.exists(base_dir):
            for root, dirs, files in os.walk(base_dir):
                for f in files:
                    f_lower = f.lower()
                    if f_lower == clean_key or f_lower.replace(".pdf", "") == clean_key.replace(".pdf", ""):
                        full_path = os.path.join(root, f)
                        _PDF_PATH_CACHE[clean_key] = (full_path, f)
                        return full_path, f
                        
    return None, None

def resolve_chunk_page(source: str, chunk_text: str, stored_page=None) -> int:
    """
    Resolves the actual 1-indexed page number of a chunk within its parent PDF.
    If stored_page is already > 1, trusts it.
    If stored_page is 1, 0, or None, inspects the PDF text to pinpoint the exact page.
    """
    if isinstance(stored_page, int) and stored_page > 1:
        return stored_page
        
    if not chunk_text or not source:
        return stored_page if (isinstance(stored_page, int) and stored_page > 0) else 1

    clean_text = re.sub(r"\s+", " ", chunk_text).strip()
    cache_key = (os.path.basename(source).lower(), clean_text[:80])
    if cache_key in _PAGE_LOOKUP_CACHE:
        return _PAGE_LOOKUP_CACHE[cache_key]

    full_path, _ = find_pdf_file(source)
    if not full_path or not os.path.exists(full_path):
        fallback = stored_page if (isinstance(stored_page, int) and stored_page > 0) else 1
        _PAGE_LOOKUP_CACHE[cache_key] = fallback
        return fallback

    try:
        doc = fitz.open(full_path)
        total_pages = len(doc)
        if total_pages <= 1:
            _PAGE_LOOKUP_CACHE[cache_key] = 1
            return 1

        words = clean_text.lower().split()
        probe1 = " ".join(words[:6]) if len(words) >= 6 else " ".join(words)
        probe2 = " ".join(words[2:8]) if len(words) >= 8 else ""
        probe3 = " ".join(words[:4]) if len(words) >= 4 else ""

        for idx, page in enumerate(doc):
            p_text = re.sub(r"\s+", " ", page.get_text("text")).strip().lower()
            if (probe1 and probe1 in p_text) or (probe2 and probe2 in p_text) or (probe3 and probe3 in p_text):
                actual_page = idx + 1
                _PAGE_LOOKUP_CACHE[cache_key] = actual_page
                return actual_page

    except Exception:
        pass

    fallback = stored_page if (isinstance(stored_page, int) and stored_page > 0) else 1
    _PAGE_LOOKUP_CACHE[cache_key] = fallback
    return fallback
