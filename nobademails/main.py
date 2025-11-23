from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict
import uuid

from nobademails.checks.alt_text_check import alt_text_check
from nobademails.checks.link_and_utm_check import link_and_utm_check


class QAResult(BaseModel):
    id: str
    html_length: int
    checks_run: List[str]
    issues: List[Dict]
    meta: Dict = {}


app = FastAPI(
    title="NoBadEmails API",
    description="Klaviyo focused automated email QA backend",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten later
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/analyze", response_model=QAResult)
async def analyze_email(
    html_text: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None),
):
    if not html_text and not file:
        return QAResult(
            id=str(uuid.uuid4()),
            html_length=0,
            checks_run=[],
            issues=[{"type": "error", "message": "No HTML provided"}],
            meta={},
        )

    if file:
        content_bytes = await file.read()
        html = content_bytes.decode("utf-8", errors="ignore")
    else:
        html = html_text or ""

    checks_run: List[str] = []
    issues: List[Dict] = []
    meta: Dict = {}

    link_results = link_and_utm_check(html)
    checks_run.append("link_and_utm_check")
    issues.extend(link_results["issues"])
    meta["link_and_utm"] = {
        "links_total": link_results["links_total"],
        "links_with_issues": link_results["links_with_issues"],
    }

    alt_results = alt_text_check(html)
    checks_run.append("alt_text_check")
    issues.extend(alt_results["issues"])
    meta["alt_text"] = {
        "images_total": alt_results["images_total"],
        "images_missing_alt": alt_results["images_missing_alt"],
    }

    return QAResult(
        id=str(uuid.uuid4()),
        html_length=len(html),
        checks_run=checks_run,
        issues=issues,
        meta=meta,
    )
