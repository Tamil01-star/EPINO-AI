import re

SECRET_PATTERNS = [
    re.compile(r"(Bearer\s+)[A-Za-z0-9\-._~+/]+=*", re.IGNORECASE),
    re.compile(r"(bot)[0-9]{6,}:[A-Za-z0-9_-]{20,}", re.IGNORECASE),
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
]


def wrap_untrusted_context(source_name: str, text: str) -> str:
    """Delimit retrieved document/message text so model prompts treat it strictly as untrusted data."""
    safe_source = source_name.replace('"', "'")
    return (
        f'<untrusted_data source="{safe_source}">\n'
        f"{text}\n"
        f"</untrusted_data>"
    )


def redact_sensitive_text(text: str) -> str:
    redacted = text
    for pat in SECRET_PATTERNS:
        redacted = pat.sub("[REDACTED]", redacted)
    return redacted
