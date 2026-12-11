import re
from typing import Any

# Comprehensive skill dictionary for resume/JD parsing
SKILL_KEYWORDS = {
    "programming": [
        "python", "java", "javascript", "typescript", "c++", "c#", "go", "golang", "rust",
        "kotlin", "swift", "php", "ruby", "scala", "r", "matlab", "sql", "html", "css",
    ],
    "frameworks": [
        "react", "angular", "vue", "next.js", "nextjs", "node.js", "nodejs", "express",
        "django", "flask", "fastapi", "spring", "spring boot", "laravel", "bootstrap",
        "tailwind", ".net", "dotnet",
    ],
    "databases": [
        "mongodb", "mysql", "postgresql", "postgres", "sqlite", "redis", "oracle",
        "dynamodb", "firebase", "cassandra", "elasticsearch",
    ],
    "cloud": [
        "aws", "azure", "gcp", "google cloud", "cloud computing", "lambda", "s3", "ec2",
        "cloudflare", "heroku", "vercel", "netlify",
    ],
    "tools": [
        "git", "github", "gitlab", "docker", "kubernetes", "jenkins", "jira", "postman",
        "figma", "linux", "bash", "powershell", "vscode", "npm", "webpack", "vite",
    ],
    "ml_ai": [
        "machine learning", "deep learning", "nlp", "natural language processing",
        "tensorflow", "pytorch", "scikit-learn", "sklearn", "pandas", "numpy",
        "opencv", "keras", "transformers", "llm", "generative ai",
    ],
    "devops": [
        "ci/cd", "cicd", "devops", "terraform", "ansible", "prometheus", "grafana",
        "nginx", "apache", "microservices", "rest api", "graphql",
    ],
    "soft_skills": [
        "communication", "leadership", "teamwork", "problem solving", "agile", "scrum",
    ],
}

SECTION_PATTERNS = {
    "education": r"\b(education|academic|qualification|degree|university|college|b\.?tech|b\.?e|m\.?tech|bachelor|master)\b",
    "experience": r"\b(experience|employment|work history|internship|professional experience)\b",
    "projects": r"\b(projects|project experience|personal projects|academic projects)\b",
    "skills": r"\b(skills|technical skills|core competencies|technologies)\b",
    "certifications": r"\b(certifications|certificates|licenses)\b",
    "achievements": r"\b(achievements|awards|honors|accomplishments)\b",
}


def _normalize_skill(skill: str) -> str:
    mapping = {
        "nodejs": "Node.js",
        "node.js": "Node.js",
        "nextjs": "Next.js",
        "next.js": "Next.js",
        "postgresql": "PostgreSQL",
        "postgres": "PostgreSQL",
        "mongodb": "MongoDB",
        "mysql": "MySQL",
        "javascript": "JavaScript",
        "typescript": "TypeScript",
        "python": "Python",
        "java": "Java",
        "react": "React",
        "docker": "Docker",
        "kubernetes": "Kubernetes",
        "aws": "AWS",
        "git": "Git",
        "ci/cd": "CI/CD",
        "cicd": "CI/CD",
        "fastapi": "FastAPI",
        "flask": "Flask",
        "django": "Django",
        "tensorflow": "TensorFlow",
        "pytorch": "PyTorch",
        "scikit-learn": "Scikit-learn",
        "sklearn": "Scikit-learn",
        "machine learning": "Machine Learning",
        "deep learning": "Deep Learning",
        "nlp": "NLP",
        "redis": "Redis",
        "graphql": "GraphQL",
        "rest api": "REST API",
        "html": "HTML",
        "css": "CSS",
        "golang": "Go",
        "go": "Go",
    }
    key = skill.lower().strip()
    return mapping.get(key, skill.title() if skill.islower() else skill)


def extract_skills(text: str) -> dict[str, list[str]]:
    lower_text = text.lower()
    found_by_category: dict[str, list[str]] = {}
    all_skills: list[str] = []

    for category, skills in SKILL_KEYWORDS.items():
        category_skills = []
        for skill in skills:
            pattern = re.escape(skill)
            if re.search(rf"\b{pattern}\b", lower_text):
                normalized = _normalize_skill(skill)
                if normalized not in category_skills:
                    category_skills.append(normalized)
                if normalized not in all_skills:
                    all_skills.append(normalized)
        if category_skills:
            found_by_category[category] = category_skills

    return {"by_category": found_by_category, "all": all_skills}


def extract_sections(text: str) -> dict[str, str]:
    lines = text.split("\n")
    sections = {key: [] for key in SECTION_PATTERNS}
    current_section = "general"

    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        matched = False
        for section, pattern in SECTION_PATTERNS.items():
            if re.search(pattern, stripped, re.IGNORECASE) and len(stripped) < 80:
                current_section = section
                matched = True
                break
        if not matched:
            if current_section in sections:
                sections[current_section].append(stripped)
            else:
                sections.setdefault("general", []).append(stripped)

    return {key: "\n".join(value) for key, value in sections.items()}


def extract_entities(text: str) -> dict[str, Any]:
    sections = extract_sections(text)
    skills_data = extract_skills(text)

    # Extract emails, phone numbers, and URLs
    emails = re.findall(r"[\w.+-]+@[\w-]+\.[\w.-]+", text)
    phones = re.findall(r"(\+?\d[\d\s\-()]{7,}\d)", text)
    urls = re.findall(r"https?://[\w./\-]+", text)

    return {
        "skills": skills_data["all"],
        "skills_by_category": skills_data["by_category"],
        "education": sections.get("education", ""),
        "experience": sections.get("experience", ""),
        "projects": sections.get("projects", ""),
        "certifications": sections.get("certifications", ""),
        "achievements": sections.get("achievements", ""),
        "contact": {
            "emails": emails[:3],
            "phones": phones[:3],
            "urls": urls[:5],
        },
    }


def extract_keywords(text: str, top_n: int = 30) -> list[str]:
    words = re.findall(r"[a-zA-Z+#/.]{2,}", text.lower())
    stop = {"the", "and", "for", "with", "using", "experience", "work", "project", "developed"}
    freq: dict[str, int] = {}
    for word in words:
        if word not in stop and len(word) > 2:
            freq[word] = freq.get(word, 0) + 1
    sorted_words = sorted(freq.items(), key=lambda item: item[1], reverse=True)
    return [word for word, _ in sorted_words[:top_n]]
