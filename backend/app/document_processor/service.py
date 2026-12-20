import csv
from pathlib import Path
from typing import Any

from app.core.errors import EpinoAppException, EpinoError, EpinoErrorCode
from app.model_manager.adapter import model_manager
from app.security.path_guard import validate_authorized_path
from app.security.prompt_guard import wrap_untrusted_context


def extract_document_sections(file_path: str) -> list[dict[str, str]]:
    """Extracts text from PDF, DOCX, TXT, CSV, or XLSX inside authorized folders with source locations."""
    resolved = validate_authorized_path(file_path, require_write=False)
    suffix = resolved.suffix.lower()

    if suffix == ".pdf":
        try:
            import fitz  # PyMuPDF
        except ImportError as exc:
            raise EpinoAppException(
                EpinoError(
                    code=EpinoErrorCode.UNSUPPORTED_FILE_FORMAT,
                    user_message="PyMuPDF (pymupdf) is required to read PDF files.",
                    remediation="Install backend dependencies from backend/requirements.txt.",
                    retryable=False,
                ),
                status_code=500,
            ) from exc
        sections: list[dict[str, str]] = []
        with fitz.open(resolved) as doc:
            for idx, page in enumerate(doc, start=1):
                text = page.get_text("text").strip()
                if text:
                    sections.append(
                        {"file_path": str(resolved), "location": f"page {idx}", "text": text}
                    )
        return sections

    if suffix == ".docx":
        try:
            import docx
        except ImportError as exc:
            raise EpinoAppException(
                EpinoError(
                    code=EpinoErrorCode.UNSUPPORTED_FILE_FORMAT,
                    user_message="python-docx is required to read DOCX files.",
                    remediation="Install backend dependencies from backend/requirements.txt.",
                    retryable=False,
                ),
                status_code=500,
            ) from exc
        doc = docx.Document(str(resolved))
        paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
        return [
            {
                "file_path": str(resolved),
                "location": "document body",
                "text": "\n".join(paragraphs),
            }
        ]

    if suffix in (".txt", ".md"):
        text = resolved.read_text(encoding="utf-8", errors="replace").strip()
        return [{"file_path": str(resolved), "location": "full text", "text": text}]

    if suffix == ".csv":
        rows: list[str] = []
        with resolved.open("r", encoding="utf-8", errors="replace", newline="") as handle:
            reader = csv.reader(handle)
            for row in reader:
                rows.append(", ".join(row))
        return [{"file_path": str(resolved), "location": "csv rows", "text": "\n".join(rows)}]

    if suffix == ".xlsx":
        try:
            import openpyxl
        except ImportError as exc:
            raise EpinoAppException(
                EpinoError(
                    code=EpinoErrorCode.UNSUPPORTED_FILE_FORMAT,
                    user_message="openpyxl is required to read XLSX files.",
                    remediation="Install backend dependencies from backend/requirements.txt.",
                    retryable=False,
                ),
                status_code=500,
            ) from exc
        wb = openpyxl.load_workbook(resolved, data_only=True, read_only=True)
        sections = []
        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            lines = [
                ", ".join("" if c is None else str(c) for c in row)
                for row in ws.iter_rows(values_only=True)
            ]
            content = "\n".join(line for line in lines if line.strip())
            if content:
                sections.append(
                    {
                        "file_path": str(resolved),
                        "location": f"sheet '{sheet_name}'",
                        "text": content,
                    }
                )
        return sections

    raise EpinoAppException(
        EpinoError(
            code=EpinoErrorCode.UNSUPPORTED_FILE_FORMAT,
            user_message=f"Unsupported document format: '{suffix}'.",
            remediation="Supported document formats are PDF, DOCX, TXT, CSV, and XLSX.",
            retryable=False,
        ),
        status_code=400,
    )


async def process_document_action(
    action: str, file_paths: list[str], question: str | None = None
) -> dict[str, Any]:
    all_sections: list[dict[str, str]] = []
    for path in file_paths:
        all_sections.extend(extract_document_sections(path))

    if action == "extract":
        return {"sections": all_sections}

    context_blocks = [
        wrap_untrusted_context(f"{s['file_path']} ({s['location']})", s["text"][:6000])
        for s in all_sections
    ]
    joined = "\n\n".join(context_blocks)
    if action == "summarize":
        instruction = (
            "Summarize the provided documents accurately using only facts present in the text. "
            "Cite file names and page/sheet locations."
        )
    elif action == "compare":
        instruction = (
            "Compare the provided documents, highlighting key similarities, differences, and citations."
        )
    else:
        instruction = (
            f"Answer this question using ONLY the provided document excerpts and cite exact sources/pages. "
            f"If the answer is not present, state that clearly.\nQuestion: {question or ''}"
        )

    reply = await model_manager.generate(f"{instruction}\n\n{joined}")
    citations = [
        {
            "file_path": s["file_path"],
            "page_or_location": s["location"],
            "snippet": s["text"][:220],
        }
        for s in all_sections[:8]
    ]
    return {"answer": reply, "citations": citations}
