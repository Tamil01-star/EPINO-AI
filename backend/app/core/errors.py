from enum import Enum
from pydantic import BaseModel


class EpinoErrorCode(str, Enum):
    MODEL_UNAVAILABLE = "MODEL_UNAVAILABLE"
    MODEL_LOAD_FAILED = "MODEL_LOAD_FAILED"
    API_CONNECTION_FAILED = "API_CONNECTION_FAILED"
    INVALID_AI_RESPONSE = "INVALID_AI_RESPONSE"
    UNSUPPORTED_FILE_FORMAT = "UNSUPPORTED_FILE_FORMAT"
    FILE_ACCESS_DENIED = "FILE_ACCESS_DENIED"
    FOLDER_PERMISSION_REVOKED = "FOLDER_PERMISSION_REVOKED"
    DATABASE_CONNECTION_FAILED = "DATABASE_CONNECTION_FAILED"
    EMBEDDING_GENERATION_FAILED = "EMBEDDING_GENERATION_FAILED"
    MEDIA_PROCESSING_FAILED = "MEDIA_PROCESSING_FAILED"
    COMMUNICATION_API_FAILED = "COMMUNICATION_API_FAILED"
    NETWORK_UNAVAILABLE = "NETWORK_UNAVAILABLE"
    TASK_CANCELLED = "TASK_CANCELLED"
    INSUFFICIENT_STORAGE = "INSUFFICIENT_STORAGE"


class EpinoError(BaseModel):
    code: EpinoErrorCode
    user_message: str
    remediation: str
    retryable: bool = False


class EpinoAppException(Exception):
    """Typed domain exception surfaced cleanly through FastAPI error handlers."""

    def __init__(self, error: EpinoError, status_code: int = 400) -> None:
        super().__init__(error.user_message)
        self.error = error
        self.status_code = status_code
