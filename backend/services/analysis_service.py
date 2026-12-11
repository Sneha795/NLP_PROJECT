import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import uuid4

# Add project root to path for ML module imports
PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from ml.preprocessing.text_preprocessor import preprocess_document
from ml.recommendation.roadmap import (
    build_skill_category_chart,
    calculate_completeness,
    generate_learning_roadmap,
)
from ml.resume_parser.parser import extract_entities, extract_keywords, extract_skills
from ml.similarity.matcher import calculate_ats_score, calculate_keyword_coverage, get_resume_strength

from services.gemini_service import (
    generate_job_description,
    get_interview_questions,
    get_project_suggestions,
    get_resume_improvements,
)
from utils.database import get_database


def resolve_job_description(jd_mode: str, job_description: str | None, company: str | None, role: str | None) -> tuple[str, str, str]:
    mode = jd_mode.lower().strip()
    if mode == "upload" or mode == "paste":
        if not job_description or not job_description.strip():
            raise ValueError("Job description text is required for upload/paste mode.")
        return job_description.strip(), company or "Custom Company", role or "Target Role"
    if mode == "generate":
        if not company or not role:
            raise ValueError("Company and role are required for AI-generated job description.")
        generated = generate_job_description(company.strip(), role.strip())
        return generated, company.strip(), role.strip()
    raise ValueError("Invalid jd_mode. Use upload, paste, or generate.")


def analyze_resume(
    user_id: str,
    resume_text: str,
    jd_mode: str,
    job_description: str | None = None,
    company: str | None = None,
    role: str | None = None,
) -> dict[str, Any]:
    jd_text, resolved_company, resolved_role = resolve_job_description(
        jd_mode, job_description, company, role
    )

    resume_preprocessed = preprocess_document(resume_text)
    jd_preprocessed = preprocess_document(jd_text)

    resume_parsed = extract_entities(resume_text)
    jd_parsed = extract_entities(jd_text)

    resume_skills = resume_parsed["skills"]
    jd_skills = jd_parsed["skills"]

    # If JD has fewer extracted skills, supplement with keywords
    if len(jd_skills) < 5:
        extra_keywords = extract_keywords(jd_text, top_n=20)
        for kw in extra_keywords:
            normalized_list = extract_skills(kw)["all"]
            for skill in normalized_list:
                if skill not in jd_skills:
                    jd_skills.append(skill)

    scores = calculate_ats_score(resume_text, jd_text, resume_skills, jd_skills)
    keyword_data = calculate_keyword_coverage(resume_text, extract_keywords(jd_text, top_n=25))

    roadmap = generate_learning_roadmap(scores["missing_skills"])
    improvements = get_resume_improvements(resume_text, resolved_role, resolved_company)
    project_suggestions = get_project_suggestions(scores["missing_skills"])
    interview_questions = get_interview_questions(resume_text, resolved_role, resolved_company)

    completeness = calculate_completeness(resume_parsed)
    skill_chart = build_skill_category_chart(resume_parsed.get("skills_by_category", {}))

    analysis = {
        "_id": str(uuid4()),
        "user_id": user_id,
        "company": resolved_company,
        "role": resolved_role,
        "jd_mode": jd_mode,
        "resume_match_score": scores["resume_match_score"],
        "ats_score": scores["ats_score"],
        "skill_match_percentage": scores["skill_match_percentage"],
        "semantic_score": scores["semantic_score"],
        "resume_strength": get_resume_strength(scores["resume_match_score"]),
        "skills_present": scores["matched_skills"],
        "skills_missing": scores["missing_skills"],
        "important_keywords_missing": keyword_data["missing_keywords"][:15],
        "important_keywords_found": keyword_data["found_keywords"][:15],
        "keyword_coverage": keyword_data["keyword_coverage"],
        "learning_roadmap": roadmap,
        "resume_improvements": improvements,
        "project_suggestions": project_suggestions,
        "interview_questions": interview_questions,
        "charts": {
            "skill_pie": {
                "matched": len(scores["matched_skills"]),
                "missing": len(scores["missing_skills"]),
            },
            "skill_categories": skill_chart,
            "completeness": completeness,
            "keyword_coverage": keyword_data["keyword_coverage"],
            "ats_score": scores["ats_score"],
            "resume_match_score": scores["resume_match_score"],
        },
        "parsed_resume": {
            "skills": resume_skills,
            "education": resume_parsed.get("education", "")[:500],
            "projects": resume_parsed.get("projects", "")[:500],
            "experience": resume_parsed.get("experience", "")[:500],
        },
        "job_description": jd_text[:5000],
        "similarity_method": scores["method"],
        "created_at": datetime.now(timezone.utc),
    }

    get_database()["analyses"].insert_one(analysis)
    analysis["id"] = analysis.pop("_id")
    return analysis


def get_user_analyses(user_id: str) -> list[dict[str, Any]]:
    db = get_database()
    analyses = db["analyses"].find({"user_id": user_id}).sort("created_at", -1)
    results = []
    for item in analyses:
        results.append({
            "id": item["_id"],
            "company": item.get("company"),
            "role": item.get("role"),
            "resume_match_score": item.get("resume_match_score"),
            "ats_score": item.get("ats_score"),
            "resume_strength": item.get("resume_strength"),
            "created_at": item.get("created_at"),
        })
    return results


def get_analysis_by_id(user_id: str, analysis_id: str) -> dict[str, Any] | None:
    db = get_database()
    item = db["analyses"].find_one({"_id": analysis_id, "user_id": user_id})
    if not item:
        return None
    item["id"] = item.pop("_id")
    return item


def delete_analysis(user_id: str, analysis_id: str) -> bool:
    result = get_database()["analyses"].delete_one({"_id": analysis_id, "user_id": user_id})
    return result.deleted_count > 0


def get_admin_statistics() -> dict[str, Any]:
    db = get_database()
    total_users = db["users"].count_documents({})
    total_analyses = db["analyses"].count_documents({})

    pipeline_avg = [{"$group": {"_id": None, "avg": {"$avg": "$ats_score"}}}]
    avg_result = list(db["analyses"].aggregate(pipeline_avg))
    average_ats = round(avg_result[0]["avg"], 2) if avg_result else 0.0

    def top_field(field: str, limit: int = 5):
        pipeline = [
            {"$group": {"_id": f"${field}", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}},
            {"$limit": limit},
        ]
        return [{"name": doc["_id"], "count": doc["count"]} for doc in db["analyses"].aggregate(pipeline)]

    missing_skills_pipeline = [
        {"$unwind": "$skills_missing"},
        {"$group": {"_id": "$skills_missing", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": 10},
    ]
    missing_skills = [
        {"skill": doc["_id"], "count": doc["count"]}
        for doc in db["analyses"].aggregate(missing_skills_pipeline)
    ]

    return {
        "total_users": total_users,
        "total_analyses": total_analyses,
        "average_ats_score": average_ats,
        "most_analyzed_companies": top_field("company"),
        "most_searched_roles": top_field("role"),
        "most_missing_skills": missing_skills,
    }
