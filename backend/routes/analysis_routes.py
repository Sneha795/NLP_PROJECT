from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import Response

from services.analysis_service import (
    analyze_resume,
    delete_analysis,
    get_analysis_by_id,
    get_user_analyses,
)
from services.pdf_service import (
    generate_analysis_report,
    generate_improvements_report,
    generate_roadmap_report,
)
from utils.auth import get_current_user
from utils.pdf_extractor import extract_text_from_upload

router = APIRouter(prefix="/analysis", tags=["Analysis"])


@router.post("/analyze")
async def run_analysis(
    jd_mode: str = Form(...),
    resume: UploadFile = File(...),
    job_description: str | None = Form(None),
    company: str | None = Form(None),
    role: str | None = Form(None),
    jd_file: UploadFile | None = File(None),
    current_user: dict = Depends(get_current_user),
):
    try:
        resume_bytes = await resume.read()
        resume_text = extract_text_from_upload(resume.filename, resume_bytes)
        if not resume_text.strip():
            raise ValueError("Could not extract text from resume.")

        final_jd = job_description
        if jd_mode == "upload" and jd_file is not None:
            jd_bytes = await jd_file.read()
            final_jd = extract_text_from_upload(jd_file.filename, jd_bytes)

        result = analyze_resume(
            user_id=current_user["id"],
            resume_text=resume_text,
            jd_mode=jd_mode,
            job_description=final_jd,
            company=company,
            role=role,
        )
        return result
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {exc}") from exc


@router.get("/history")
async def history(current_user: dict = Depends(get_current_user)):
    return get_user_analyses(current_user["id"])


@router.get("/{analysis_id}")
async def get_analysis(analysis_id: str, current_user: dict = Depends(get_current_user)):
    analysis = get_analysis_by_id(current_user["id"], analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    return analysis


@router.delete("/{analysis_id}")
async def remove_analysis(analysis_id: str, current_user: dict = Depends(get_current_user)):
    deleted = delete_analysis(current_user["id"], analysis_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Analysis not found")
    return {"message": "Analysis deleted successfully"}


@router.get("/{analysis_id}/download/{report_type}")
async def download_report(
    analysis_id: str,
    report_type: str,
    current_user: dict = Depends(get_current_user),
):
    analysis = get_analysis_by_id(current_user["id"], analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")

    if report_type == "analysis":
        pdf_bytes = generate_analysis_report(analysis)
        filename = "resume-analysis-report.pdf"
    elif report_type == "roadmap":
        pdf_bytes = generate_roadmap_report(analysis.get("learning_roadmap", []))
        filename = "learning-roadmap.pdf"
    elif report_type == "improvements":
        pdf_bytes = generate_improvements_report(analysis.get("resume_improvements", {}))
        filename = "resume-improvements.pdf"
    else:
        raise HTTPException(status_code=400, detail="Invalid report type")

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
