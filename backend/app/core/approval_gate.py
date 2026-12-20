import hashlib
import secrets
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any, Callable, Awaitable

from app.core.errors import EpinoAppException, EpinoError, EpinoErrorCode
from app.core.schemas import ApprovalActionType


@dataclass
class PendingApprovalEntry:
    token: str
    task_id: str
    action_type: ApprovalActionType
    tool_name: str
    target: str
    platform_or_scope: str
    payload: dict[str, Any]
    payload_hash: str
    expires_at: datetime
    executor: Callable[[dict[str, Any]], Awaitable[dict[str, Any]]]


class ApprovalGate:
    """Single-use cryptographic Approval Gate enforcing Step 6 before sensitive actions."""

    def __init__(self, ttl_minutes: int = 15) -> None:
        self._ttl = timedelta(minutes=ttl_minutes)
        self._pending: dict[str, PendingApprovalEntry] = {}

    @staticmethod
    def _hash_payload(payload: dict[str, Any]) -> str:
        raw = repr(sorted(payload.items())).encode("utf-8")
        return hashlib.sha256(raw).hexdigest()

    def register(
        self,
        task_id: str,
        action_type: ApprovalActionType,
        tool_name: str,
        target: str,
        platform_or_scope: str,
        payload: dict[str, Any],
        executor: Callable[[dict[str, Any]], Awaitable[dict[str, Any]]],
    ) -> str:
        token = secrets.token_urlsafe(24)
        entry = PendingApprovalEntry(
            token=token,
            task_id=task_id,
            action_type=action_type,
            tool_name=tool_name,
            target=target,
            platform_or_scope=platform_or_scope,
            payload=payload,
            payload_hash=self._hash_payload(payload),
            expires_at=datetime.now(timezone.utc) + self._ttl,
            executor=executor,
        )
        self._pending[token] = entry
        return token

    def consume(self, token: str) -> PendingApprovalEntry:
        entry = self._pending.pop(token, None)
        if entry is None:
            raise EpinoAppException(
                EpinoError(
                    code=EpinoErrorCode.TASK_CANCELLED,
                    user_message="Approval token is invalid or already consumed.",
                    remediation="Re-run the command to generate a fresh approval preview.",
                    retryable=False,
                ),
                status_code=400,
            )
        if datetime.now(timezone.utc) > entry.expires_at:
            raise EpinoAppException(
                EpinoError(
                    code=EpinoErrorCode.TASK_CANCELLED,
                    user_message="Approval request expired before confirmation.",
                    remediation="Re-run the command and confirm within 15 minutes.",
                    retryable=True,
                ),
                status_code=408,
            )
        return entry
