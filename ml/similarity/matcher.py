from typing import Any

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Lazy-loaded Sentence-BERT model
_sbert_model = None
_sbert_available = None


def _get_sbert_model():
    global _sbert_model, _sbert_available
    if _sbert_available is False:
        return None
    if _sbert_model is None:
        try:
            from sentence_transformers import SentenceTransformer
            _sbert_model = SentenceTransformer("all-MiniLM-L6-v2")
            _sbert_available = True
        except Exception:
            _sbert_available = False
            _sbert_model = None
    return _sbert_model


def calculate_tfidf_similarity(text1: str, text2: str) -> float:
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), max_features=5000)
    matrix = vectorizer.fit_transform([text1, text2])
    score = cosine_similarity(matrix[0:1], matrix[1:2])[0][0]
    return round(float(score) * 100, 2)


def calculate_sbert_similarity(text1: str, text2: str) -> float | None:
    model = _get_sbert_model()
    if model is None:
        return None
    embeddings = model.encode([text1, text2], convert_to_numpy=True)
    score = cosine_similarity([embeddings[0]], [embeddings[1]])[0][0]
    return round(float(score) * 100, 2)


def calculate_skill_match(resume_skills: list[str], jd_skills: list[str]) -> dict[str, Any]:
    resume_set = {skill.lower() for skill in resume_skills}
    jd_set = {skill.lower() for skill in jd_skills}

    matched = [skill for skill in jd_skills if skill.lower() in resume_set]
    missing = [skill for skill in jd_skills if skill.lower() not in resume_set]

    percentage = round((len(matched) / len(jd_set)) * 100, 2) if jd_set else 0.0
    return {
        "matched_skills": matched,
        "missing_skills": missing,
        "skill_match_percentage": percentage,
    }


def calculate_keyword_coverage(resume_text: str, jd_keywords: list[str]) -> dict[str, Any]:
    resume_lower = resume_text.lower()
    found = [kw for kw in jd_keywords if kw.lower() in resume_lower]
    missing = [kw for kw in jd_keywords if kw.lower() not in resume_lower]
    coverage = round((len(found) / len(jd_keywords)) * 100, 2) if jd_keywords else 0.0
    return {
        "found_keywords": found,
        "missing_keywords": missing,
        "keyword_coverage": coverage,
    }


def calculate_ats_score(
    resume_text: str,
    jd_text: str,
    resume_skills: list[str],
    jd_skills: list[str],
) -> dict[str, Any]:
    sbert_score = calculate_sbert_similarity(resume_text, jd_text)
    tfidf_score = calculate_tfidf_similarity(resume_text, jd_text)
    semantic_score = sbert_score if sbert_score is not None else tfidf_score

    skill_data = calculate_skill_match(resume_skills, jd_skills)
    skill_score = skill_data["skill_match_percentage"]

    # Weighted ATS score combining semantic similarity and skill overlap
    ats_score = round((semantic_score * 0.55) + (skill_score * 0.45), 2)
    resume_match = round((semantic_score * 0.6) + (skill_score * 0.4), 2)

    return {
        "ats_score": ats_score,
        "resume_match_score": resume_match,
        "semantic_score": semantic_score,
        "tfidf_score": tfidf_score,
        "skill_match_percentage": skill_score,
        "matched_skills": skill_data["matched_skills"],
        "missing_skills": skill_data["missing_skills"],
        "method": "sentence-bert" if sbert_score is not None else "tf-idf",
    }


def get_resume_strength(score: float) -> str:
    if score >= 85:
        return "Excellent"
    if score >= 70:
        return "Good"
    if score >= 50:
        return "Average"
    return "Needs Improvement"
