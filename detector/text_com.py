import re
import nltk
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer
from fuzzywuzzy import fuzz

# Make sure to install and download these:
# pip install fuzzywuzzy python-Levenshtein
# nltk.download('stopwords')

# Lightweight fallback stopword list to avoid runtime NLTK downloads
_FALLBACK_STOPWORDS = {
    "a","an","and","are","as","at","be","but","by","for","if","in","into","is","it","no","not",
    "of","on","or","such","that","the","their","then","there","these","they","this","to","was","will","with"
}

def _get_stopwords():
    try:
        return set(stopwords.words('english'))
    except LookupError:
        # Avoid crashing if NLTK data is missing
        return _FALLBACK_STOPWORDS

def compare_text_advanced(main_text, phish_text):
    stop_words = _get_stopwords()
    stemmer = PorterStemmer()

    def preprocess(text):
        tokens = re.findall(r'\w+', text.lower())
        filtered = [stemmer.stem(w) for w in tokens if w not in stop_words]
        return set(filtered)

    tokens1 = preprocess(main_text)
    tokens2 = preprocess(phish_text)

    intersection = len(tokens1 & tokens2)
    union = len(tokens1 | tokens2)

    jaccard = intersection / union if union > 0 else 0.0

    # Fuzzy fallback if low similarity
    if jaccard < 0.7:
        joined1 = " ".join(tokens1)
        joined2 = " ".join(tokens2)
        fuzzy_score = fuzz.partial_ratio(joined1, joined2) / 100.0

        # Weighted combination to avoid overtrusting fuzzy
        final_score = max(jaccard, fuzzy_score * 0.9 + jaccard * 0.1)
    else:
        final_score = jaccard

    return final_score
