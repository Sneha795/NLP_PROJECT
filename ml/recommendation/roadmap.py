from typing import Any

RESOURCE_MAP = {
    "docker": [
        "Docker Official Documentation",
        "FreeCodeCamp Docker Course",
        "YouTube Docker Crash Course",
    ],
    "kubernetes": [
        "Kubernetes Official Docs",
        "TechWorld with Nana Kubernetes Tutorial",
        "KodeKloud Free Labs",
    ],
    "aws": [
        "AWS Free Tier Documentation",
        "AWS Skill Builder Free Courses",
        "YouTube AWS Cloud Practitioner Crash Course",
    ],
    "react": [
        "React Official Documentation",
        "FreeCodeCamp React Course",
        "Scrimba React Bootcamp",
    ],
    "python": [
        "Python Official Docs",
        "FreeCodeCamp Python Course",
        "NPTEL Python Programming",
    ],
    "java": [
        "Oracle Java Tutorials",
        "GeeksforGeeks Java",
        "Coursera Java Programming (Audit Free)",
    ],
    "mongodb": [
        "MongoDB University Free Courses",
        "MongoDB Official Docs",
        "W3Schools MongoDB Tutorial",
    ],
    "redis": [
        "Redis Official Documentation",
        "Redis University Free Courses",
        "YouTube Redis Crash Course",
    ],
    "ci/cd": [
        "GitHub Actions Documentation",
        "GitLab CI/CD Docs",
        "Roadmap.sh DevOps Guide",
    ],
    "machine learning": [
        "Scikit-learn Documentation",
        "Coursera ML by Andrew Ng (Audit Free)",
        "Kaggle Learn Modules",
    ],
    "node.js": [
        "Node.js Official Docs",
        "FreeCodeCamp Node.js Course",
        "MDN Web Docs",
    ],
    "typescript": [
        "TypeScript Handbook",
        "FreeCodeCamp TypeScript Course",
        "Official TypeScript Docs",
    ],
    "graphql": [
        "GraphQL Official Docs",
        "How to GraphQL Free Tutorial",
        "Apollo GraphQL Docs",
    ],
    "tensorflow": [
        "TensorFlow Official Tutorials",
        "Coursera TensorFlow in Practice",
        "YouTube TensorFlow 2.0 Complete Course",
    ],
    "default": [
        "Official Documentation",
        "FreeCodeCamp Course",
        "GeeksforGeeks Tutorials",
        "Roadmap.sh Learning Path",
        "YouTube Crash Course",
    ],
}

DIFFICULTY_MAP = {
    "docker": "Intermediate",
    "kubernetes": "Advanced",
    "aws": "Intermediate",
    "react": "Beginner",
    "python": "Beginner",
    "java": "Beginner",
    "mongodb": "Beginner",
    "redis": "Intermediate",
    "ci/cd": "Intermediate",
    "machine learning": "Advanced",
    "tensorflow": "Advanced",
    "graphql": "Intermediate",
    "typescript": "Beginner",
}


def estimate_learning_time(skill: str) -> str:
    difficulty = DIFFICULTY_MAP.get(skill.lower(), "Intermediate")
    if difficulty == "Beginner":
        return "3 Days"
    if difficulty == "Intermediate":
        return "5 Days"
    return "7 Days"


def generate_learning_roadmap(missing_skills: list[str]) -> list[dict[str, Any]]:
    roadmap = []
    for skill in missing_skills[:10]:
        key = skill.lower()
        resources = RESOURCE_MAP.get(key, RESOURCE_MAP["default"])
        roadmap.append({
            "skill": skill,
            "difficulty": DIFFICULTY_MAP.get(key, "Intermediate"),
            "estimated_time": estimate_learning_time(skill),
            "resources": resources,
        })
    return roadmap


def calculate_completeness(parsed_resume: dict[str, Any]) -> dict[str, int]:
    sections = {
        "education": bool(parsed_resume.get("education")),
        "projects": bool(parsed_resume.get("projects")),
        "skills": bool(parsed_resume.get("skills")),
        "experience": bool(parsed_resume.get("experience")),
        "achievements": bool(parsed_resume.get("achievements")),
    }
    return {key: 100 if value else 35 for key, value in sections.items()}


def build_skill_category_chart(skills_by_category: dict[str, list[str]]) -> dict[str, int]:
    return {category.replace("_", " ").title(): len(values) for category, values in skills_by_category.items()}
