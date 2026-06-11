"""Core result types for dispatch job lifecycles.

Example:
    >>> success = JobSuccess(job_id="job-123", value={"status": "ok"}, duration_ms=42)
    >>> success.to_dict()["kind"]
    'success'
    >>> pending = JobPending(job_id="job-123", queued_at=datetime(2026, 1, 1))
    >>> pending.to_dict()["job_id"]
    'job-123'
"""

from __future__ import annotations

from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, Field


class JobSuccess(BaseModel):
    """Successful job completion payload."""

    kind: Literal["success"] = "success"
    job_id: str
    value: dict[str, object]
    duration_ms: int

    def to_dict(self) -> dict[str, object]:
        """Return a plain dictionary representation."""
        return self.model_dump()


class JobError(BaseModel):
    """Failed job payload with retry guidance."""

    kind: Literal["error"] = "error"
    job_id: str
    error_type: str
    message: str
    retryable: bool

    def to_dict(self) -> dict[str, object]:
        """Return a plain dictionary representation."""
        return self.model_dump()


class JobPending(BaseModel):
    """Queued job payload."""

    kind: Literal["pending"] = "pending"
    job_id: str
    queued_at: datetime

    def to_dict(self) -> dict[str, object]:
        """Return a plain dictionary representation."""
        return self.model_dump()


JobResult = Annotated[JobSuccess | JobError | JobPending, Field(discriminator="kind")]

