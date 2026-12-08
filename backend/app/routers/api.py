from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from app.services import patch

router = APIRouter()


class PolicyBody(BaseModel):
    key: str
    value: str


class ResumeBody(BaseModel):
    policy: str = Field(description="续传或作废")


@router.get("/devices")
def devices():
    return patch.list_devices()


@router.get("/versions")
def versions():
    return patch.list_versions()


@router.get("/jobs")
def jobs():
    return patch.list_jobs()


@router.get("/jobs/{job_id}")
def job_one(job_id: str):
    row = patch.get_job(job_id)
    if not row:
        raise HTTPException(404, "任务不存在")
    return row


@router.get("/chunks")
def chunks(job_id: str | None = None):
    return patch.list_chunks(job_id)


@router.get("/staging")
def staging():
    return patch.list_staging()


@router.get("/policies")
def policies():
    return patch.list_policies()


@router.post("/policies")
def policies_set(body: PolicyBody):
    return patch.set_policy(body.key, body.value)


@router.get("/events")
def events():
    return patch.list_events()


@router.get("/version-compare")
def version_compare():
    return patch.version_compare()


@router.get("/verify")
def verify():
    return patch.verify_consistency()


@router.post("/jobs/{job_id}/advance-chunk")
def advance(job_id: str):
    return patch.advance_chunk(job_id)


@router.post("/jobs/{job_id}/resume-policy")
def resume_policy(job_id: str, body: ResumeBody):
    out = patch.set_resume_policy(job_id, body.policy)
    if not out.get("ok"):
        raise HTTPException(400, out.get("message", "失败"))
    return out


@router.post("/jobs/{job_id}/void")
def void_job(job_id: str):
    out = patch.void_job(job_id)
    if not out.get("ok"):
        raise HTTPException(400, out.get("message", "失败"))
    return out
