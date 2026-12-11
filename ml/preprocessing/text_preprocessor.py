import re
import string

# Common English stop words for resume/JD preprocessing
STOP_WORDS = {
    "a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for", "of", "with",
    "by", "from", "as", "is", "was", "are", "were", "be", "been", "being", "have", "has",
    "had", "do", "does", "did", "will", "would", "could", "should", "may", "might",
    "must", "shall", "can", "this", "that", "these", "those", "i", "you", "he", "she",
    "it", "we", "they", "what", "which", "who", "whom", "when", "where", "why", "how",
    "all", "each", "every", "both", "few", "more", "most", "other", "some", "such",
    "no", "nor", "not", "only", "own", "same", "so", "than", "too", "very", "just",
    "about", "into", "through", "during", "before", "after", "above", "below", "up",
    "down", "out", "off", "over", "under", "again", "further", "then", "once", "here",
    "there", "any", "our", "your", "their", "my", "me", "him", "her", "us", "them",
}


def clean_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r"http\S+|www\.\S+", " ", text)
    text = text.translate(str.maketrans("", "", string.punctuation))
    text = re.sub(r"\s+", " ", text).strip()
    return text


def tokenize(text: str) -> list[str]:
    return [token for token in clean_text(text).split() if token and token not in STOP_WORDS]


def lemmatize_tokens(tokens: list[str]) -> list[str]:
    # Lightweight lemmatization rules for common tech/resume suffixes
    lemmas = []
    for token in tokens:
        if token.endswith("ies") and len(token) > 4:
            lemmas.append(token[:-3] + "y")
        elif token.endswith("ing") and len(token) > 5:
            lemmas.append(token[:-3])
        elif token.endswith("ed") and len(token) > 4:
            lemmas.append(token[:-2])
        elif token.endswith("s") and len(token) > 3 and not token.endswith("ss"):
            lemmas.append(token[:-1])
        else:
            lemmas.append(token)
    return lemmas


def preprocess_document(text: str) -> dict:
    cleaned = clean_text(text)
    tokens = tokenize(text)
    lemmas = lemmatize_tokens(tokens)
    return {
        "original": text,
        "cleaned": cleaned,
        "tokens": tokens,
        "lemmas": lemmas,
    }
