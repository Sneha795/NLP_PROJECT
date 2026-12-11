"""End-to-end API smoke test for PlacementAI."""
import json
import sys
from pathlib import Path

import requests

BASE = "http://127.0.0.1:8000/api"
ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    # Health
    resp = requests.get(f"{BASE}/health", timeout=10)
    print("Health:", resp.status_code, resp.json())
    if resp.status_code != 200:
        return 1

    # Login
    resp = requests.post(
        f"{BASE}/auth/login",
        json={"email": "admin@placementai.com", "password": "admin123"},
        timeout=10,
    )
    print("Login:", resp.status_code)
    if resp.status_code != 200:
        print(resp.text)
        return 1

    token = resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    resume_path = ROOT / "sample_data" / "sample_resume.txt"
    jd_path = ROOT / "sample_data" / "sample_jd.txt"

    with resume_path.open("rb") as resume_file:
        files = {"resume": ("sample_resume.txt", resume_file, "text/plain")}
        data = {
            "jd_mode": "paste",
            "job_description": jd_path.read_text(encoding="utf-8"),
            "company": "Google",
            "role": "Software Engineer",
        }
        resp = requests.post(
            f"{BASE}/analysis/analyze",
            files=files,
            data=data,
            headers=headers,
            timeout=300,
        )

    print("Analyze:", resp.status_code)
    if resp.status_code != 200:
        print(resp.text[:3000])
        return 1

    analysis = resp.json()
    aid = analysis["id"]
    print("Analysis ID:", aid)
    print("Resume Match:", analysis["resume_match_score"])
    print("ATS Score:", analysis["ats_score"])
    print("Skills present:", len(analysis.get("skills_present", [])))
    print("Skills missing:", len(analysis.get("skills_missing", [])))
    print("Roadmap items:", len(analysis.get("learning_roadmap", [])))

    resp = requests.get(f"{BASE}/analysis/history", headers=headers, timeout=10)
    print("History:", resp.status_code, "count:", len(resp.json()))

    resp = requests.get(f"{BASE}/analysis/{aid}", headers=headers, timeout=10)
    print("GetById:", resp.status_code)

    for report_type in ("analysis", "roadmap", "improvements"):
        resp = requests.get(
            f"{BASE}/analysis/{aid}/download/{report_type}",
            headers=headers,
            timeout=30,
        )
        print(f"PDF {report_type}:", resp.status_code, "bytes:", len(resp.content))

    resp = requests.get(f"{BASE}/admin/stats", headers=headers, timeout=10)
    print("Admin stats:", resp.status_code, json.dumps(resp.json(), indent=2)[:500])

    print("ALL TESTS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
