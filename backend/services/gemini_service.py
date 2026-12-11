import json
import re
from typing import Any

import google.generativeai as genai

from config import get_settings


def _configure_gemini() -> bool:
    settings = get_settings()
    if not settings.gemini_api_key or settings.gemini_api_key == "your-gemini-api-key-here":
        return False
    genai.configure(api_key=settings.gemini_api_key)
    return True


def _extract_json(text: str) -> dict[str, Any]:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?", "", cleaned).strip()
        cleaned = re.sub(r"```$", "", cleaned).strip()
    return json.loads(cleaned)


def generate_job_description(company: str, role: str) -> str:
    if _configure_gemini():
        prompt = (
            f"Generate a realistic and detailed job description for the role '{role}' "
            f"at '{company}'. Include responsibilities, required skills, preferred skills, "
            f"qualifications, and tools. Return plain text only."
        )
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(prompt)
        return response.text.strip()

    return _fallback_job_description(company, role)


def _fallback_job_description(company: str, role: str) -> str:
    role_lower = role.lower()
    skills = [
        "Python", "Java", "JavaScript", "SQL", "Git", "REST APIs",
        "Data Structures", "Algorithms", "Problem Solving", "Communication",
    ]
    if "software" in role_lower or "developer" in role_lower or "engineer" in role_lower:
        skills.extend(["React", "Node.js", "Docker", "AWS", "CI/CD", "MongoDB", "Redis", "Kubernetes"])
    if "data" in role_lower:
        skills.extend(["Pandas", "NumPy", "Machine Learning", "Statistics", "TensorFlow"])
    if "frontend" in role_lower:
        skills.extend(["HTML", "CSS", "React", "TypeScript", "Responsive Design"])
    if "backend" in role_lower:
        skills.extend(["FastAPI", "Flask", "PostgreSQL", "Microservices", "Redis"])

    unique_skills = sorted(set(skills))
    return f"""
Job Title: {role}
Company: {company}

About the Role:
{company} is hiring a {role} to build scalable products and collaborate with cross-functional teams.

Responsibilities:
- Design, develop, test, and maintain high-quality software solutions
- Collaborate with product, design, and engineering teams
- Write clean, maintainable, and well-documented code
- Participate in code reviews and technical discussions
- Troubleshoot production issues and optimize performance

Required Skills:
{', '.join(unique_skills[:12])}

Preferred Skills:
{', '.join(unique_skills[12:])}

Qualifications:
- Bachelor's degree in Computer Science or related field
- Strong understanding of software development fundamentals
- Experience with version control and agile workflows
""".strip()


def get_resume_improvements(resume_text: str, role: str, company: str) -> dict[str, Any]:
    if _configure_gemini():
        prompt = f"""
Analyze this resume for a {role} role at {company}.
Return JSON with keys:
- weak_summary (string)
- better_summary (string)
- project_rewrites (array of strings)
- experience_rewrites (array of strings)
- bullet_improvements (array of strings)
- action_verbs (array of strings)
- missing_achievements (array of strings)

Resume:
{resume_text[:6000]}
"""
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(prompt)
        try:
            return _extract_json(response.text)
        except json.JSONDecodeError:
            pass

    return _fallback_resume_improvements(resume_text, role)


def _fallback_resume_improvements(resume_text: str, role: str) -> dict[str, Any]:
    first_line = resume_text.split("\n")[0][:120] if resume_text else "Experienced candidate"
    return {
        "weak_summary": first_line,
        "better_summary": (
            f"Results-driven {role} with hands-on experience building scalable applications, "
            "collaborating in agile teams, and delivering measurable impact through clean code "
            "and strong problem-solving skills."
        ),
        "project_rewrites": [
            "Built a full-stack web application using React and Node.js, improving user engagement by 25%.",
            "Developed a REST API with authentication and database integration, reducing response time by 30%.",
        ],
        "experience_rewrites": [
            "Led development of key features in a cross-functional team, improving delivery speed by 20%.",
            "Optimized backend services and database queries, reducing latency and improving reliability.",
        ],
        "bullet_improvements": [
            "Use quantifiable metrics (%, time saved, users impacted).",
            "Start bullets with strong action verbs like Built, Designed, Optimized, Implemented.",
            "Highlight technologies directly relevant to the target role.",
        ],
        "action_verbs": ["Built", "Designed", "Optimized", "Implemented", "Automated", "Deployed"],
        "missing_achievements": [
            "Add measurable outcomes for each project.",
            "Mention team size or leadership responsibilities where applicable.",
            "Include certifications or hackathon achievements if available.",
        ],
    }


def get_interview_questions(resume_text: str, role: str, company: str) -> dict[str, list[str]]:
    if _configure_gemini():
        prompt = f"""
Generate interview questions for a {role} candidate at {company} based on this resume.
Return JSON with keys: hr_questions, technical_questions, coding_questions, behavioral_questions.
Each value should be an array of 5 strings.

Resume:
{resume_text[:5000]}
"""
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(prompt)
        try:
            return _extract_json(response.text)
        except json.JSONDecodeError:
            pass

    return _fallback_interview_questions(role, company)


def _fallback_interview_questions(role: str, company: str) -> dict[str, list[str]]:
    return {
        "hr_questions": [
            f"Why do you want to join {company}?",
            "Tell me about yourself.",
            "What are your strengths and weaknesses?",
            "Where do you see yourself in 5 years?",
            "Why are you interested in this role?",
        ],
        "technical_questions": [
            "Explain the difference between SQL and NoSQL databases.",
            "What is the difference between process and thread?",
            "How does authentication differ from authorization?",
            "Explain REST API design principles.",
            "What is time complexity and why does it matter?",
        ],
        "coding_questions": [
            "Reverse a linked list.",
            "Find the first non-repeating character in a string.",
            "Implement binary search.",
            "Check if two strings are anagrams.",
            "Find the maximum subarray sum.",
        ],
        "behavioral_questions": [
            "Describe a challenging project and how you handled it.",
            "Tell me about a time you worked under a tight deadline.",
            "Describe a conflict in a team and how you resolved it.",
            "Share an example of learning a new technology quickly.",
            "Tell me about a mistake you made and what you learned.",
        ],
    }


def get_project_suggestions(missing_skills: list[str]) -> list[dict[str, str]]:
    skills_text = ", ".join(missing_skills[:6]) if missing_skills else "general software engineering"
    if _configure_gemini():
        prompt = f"""
Based on these missing skills: {skills_text}
Suggest 3 portfolio projects.
Return JSON array with objects containing: title, description, skills_used.
"""
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(prompt)
        try:
            data = _extract_json(response.text)
            if isinstance(data, list):
                return data
        except json.JSONDecodeError:
            pass

    return _fallback_project_suggestions(missing_skills)


def _fallback_project_suggestions(missing_skills: list[str]) -> list[dict[str, str]]:
    suggestions = []
    skill_set = {skill.lower() for skill in missing_skills}

    if {"docker", "kubernetes", "aws", "ci/cd"} & skill_set:
        suggestions.append({
            "title": "Containerized MERN Application",
            "description": "Deploy a full-stack app using Docker, CI/CD, and cloud hosting with monitoring.",
            "skills_used": "Docker, Kubernetes, AWS, CI/CD",
        })
    if {"machine learning", "python", "pandas", "numpy"} & skill_set:
        suggestions.append({
            "title": "Predictive Analytics Dashboard",
            "description": "Build an ML-powered dashboard with data preprocessing, model training, and visualization.",
            "skills_used": "Python, Pandas, Scikit-learn",
        })
    if {"react", "node.js", "mongodb"} & skill_set:
        suggestions.append({
            "title": "Real-time Collaboration Platform",
            "description": "Create a web app with authentication, real-time updates, and REST APIs.",
            "skills_used": "React, Node.js, MongoDB",
        })

    while len(suggestions) < 3:
        defaults = [
            {
                "title": "Microservices E-commerce Backend",
                "description": "Design scalable microservices with API gateway, caching, and message queues.",
                "skills_used": "FastAPI, Redis, Docker",
            },
            {
                "title": "DevOps CI/CD Pipeline Project",
                "description": "Automate testing and deployment for a sample application using GitHub Actions.",
                "skills_used": "Git, CI/CD, Docker",
            },
            {
                "title": "Personal Portfolio with ATS Optimization",
                "description": "Build a portfolio site showcasing projects optimized for recruiter keyword scanning.",
                "skills_used": "React, SEO, Responsive Design",
            },
        ]
        for item in defaults:
            if item not in suggestions:
                suggestions.append(item)
            if len(suggestions) >= 3:
                break

    return suggestions[:3]
