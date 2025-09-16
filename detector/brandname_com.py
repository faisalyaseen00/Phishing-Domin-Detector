from fuzzywuzzy import fuzz
import fuzzy

def compare_brand_name(main_brand, phish_brand):
    """
    Compare two brand names using exact, fuzzy, and phonetic similarity.
    
    Args:
        main_brand (str): Original brand name
        phish_brand (str): Phishing brand name extracted (OCR/Text)

    Returns:
        dict: {
            'exact_match': 0 or 1,
            'fuzzy_score': [0-1],
            'phonetic_match': 0 or 1,
            'final_score': [0-1]
        }
    """
    # Normalize
    main_brand = main_brand.lower().strip()
    phish_brand = phish_brand.lower().strip()

    # Remove non-ASCII characters for phonetic matching
    main_brand_ascii = main_brand.encode('ascii', 'ignore').decode()
    phish_brand_ascii = phish_brand.encode('ascii', 'ignore').decode()

    # Exact match
    exact_match = 1 if main_brand == phish_brand else 0

    # Fuzzy matching (Levenshtein ratio)
    fuzzy_score = fuzz.ratio(main_brand, phish_brand) / 100

    # Phonetic Matching (Double Metaphone)
    dmeta = fuzzy.DMetaphone()
    main_codes = dmeta(main_brand_ascii)
    phish_codes = dmeta(phish_brand_ascii)

    # Check if any phonetic code matches
    phonetic_match = 0
    for code1 in main_codes:
        for code2 in phish_codes:
            if code1 is not None and code2 is not None and code1 == code2:
                phonetic_match = 1
                break

    # Weighted Final Score
    final_score = (0.5 * fuzzy_score) + (0.25 * exact_match) + (0.25 * phonetic_match)

    return {
        "exact_match": exact_match,
        "fuzzy_score": round(fuzzy_score, 3),
        "phonetic_match": phonetic_match,
        "final_score": round(final_score, 3)
    }
