from pathlib import Path
import shutil
import subprocess
from typing import Any

from app.core.errors import EpinoAppException, EpinoError, EpinoErrorCode
from app.security.path_guard import validate_authorized_path


def compress_or_convert_image(
    source_path: str,
    output_path: str,
    max_width: int | None = None,
    quality: int = 80,
) -> dict[str, Any]:
    """Local OpenCV image resize/compress/convert inside authorized folders."""
    src = validate_authorized_path(source_path, require_write=False)
    dst_parent = validate_authorized_path(str(Path(output_path).parent), require_write=True)
    dst = dst_parent / Path(output_path).name

    try:
        import cv2
    except ImportError as exc:
        raise EpinoAppException(
            EpinoError(
                code=EpinoErrorCode.MEDIA_PROCESSING_FAILED,
                user_message="OpenCV (opencv-python-headless) is not installed.",
                remediation="Install backend dependencies from backend/requirements.txt.",
                retryable=False,
            ),
            status_code=500,
        ) from exc

    img = cv2.imread(str(src))
    if img is None:
        raise EpinoAppException(
            EpinoError(
                code=EpinoErrorCode.MEDIA_PROCESSING_FAILED,
                user_message=f"Could not decode image '{src.name}'.",
                remediation="Ensure the file is a valid PNG, JPEG, WEBP, or BMP image.",
                retryable=False,
            ),
            status_code=400,
        )

    if max_width and img.shape[1] > max_width:
        ratio = max_width / float(img.shape[1])
        img = cv2.resize(img, (max_width, int(img.shape[0] * ratio)), interpolation=cv2.INTER_AREA)

    ext = dst.suffix.lower()
    params: list[int] = []
    if ext in (".jpg", ".jpeg"):
        params = [cv2.IMWRITE_JPEG_QUALITY, max(10, min(100, quality))]
    elif ext == ".webp":
        params = [cv2.IMWRITE_WEBP_QUALITY, max(10, min(100, quality))]
    elif ext == ".png":
        params = [cv2.IMWRITE_PNG_COMPRESSION, 6]

    if not cv2.imwrite(str(dst), img, params):
        raise EpinoAppException(
            EpinoError(
                code=EpinoErrorCode.MEDIA_PROCESSING_FAILED,
                user_message=f"Failed to write output image '{dst}'.",
                remediation="Check folder write permissions and disk space.",
                retryable=False,
            ),
            status_code=500,
        )

    return {
        "source_path": str(src),
        "output_path": str(dst),
        "source_bytes": src.stat().st_size,
        "output_bytes": dst.stat().st_size,
    }


def extract_image_ocr(source_path: str) -> dict[str, str]:
    src = validate_authorized_path(source_path, require_write=False)
    try:
        import cv2
        import pytesseract
    except ImportError as exc:
        raise EpinoAppException(
            EpinoError(
                code=EpinoErrorCode.MEDIA_PROCESSING_FAILED,
                user_message="OpenCV and pytesseract are required for local OCR.",
                remediation="Install opencv-python-headless, pytesseract, and Tesseract OCR binary.",
                retryable=False,
            ),
            status_code=500,
        ) from exc

    img = cv2.imread(str(src))
    if img is None:
        raise EpinoAppException(
            EpinoError(
                code=EpinoErrorCode.MEDIA_PROCESSING_FAILED,
                user_message=f"Unable to load image '{src.name}' for OCR.",
                remediation="Verify the file is a supported image.",
                retryable=False,
            ),
            status_code=400,
        )
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    try:
        text = pytesseract.image_to_string(gray)
    except Exception as exc:
        raise EpinoAppException(
            EpinoError(
                code=EpinoErrorCode.MEDIA_PROCESSING_FAILED,
                user_message="Tesseract OCR binary failed or is not installed.",
                remediation=str(exc),
                retryable=False,
            ),
            status_code=500,
        ) from exc
    return {"source_path": str(src), "text": text.strip()}


def transcribe_audio_local(source_path: str, model_size: str = "base") -> dict[str, Any]:
    src = validate_authorized_path(source_path, require_write=False)
    try:
        from faster_whisper import WhisperModel
    except ImportError as exc:
        raise EpinoAppException(
            EpinoError(
                code=EpinoErrorCode.MEDIA_PROCESSING_FAILED,
                user_message="faster-whisper is not installed for local speech-to-text.",
                remediation="Install faster-whisper from backend/requirements.txt.",
                retryable=False,
            ),
            status_code=500,
        ) from exc

    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, info = model.transcribe(str(src))
    transcript = " ".join(seg.text.strip() for seg in segments).strip()
    return {
        "source_path": str(src),
        "language": info.language,
        "duration_sec": info.duration,
        "transcript": transcript,
    }


def synthesize_speech_local(text: str, output_path: str) -> dict[str, Any]:
    """Offline text-to-speech via pyttsx3 writing WAV into an authorized writable folder."""
    dst_parent = validate_authorized_path(str(Path(output_path).parent), require_write=True)
    dst = dst_parent / Path(output_path).name
    if dst.suffix.lower() not in (".wav", ".mp3", ".aiff"):
        dst = dst.with_suffix(".wav")
    try:
        import pyttsx3
    except ImportError as exc:
        raise EpinoAppException(
            EpinoError(
                code=EpinoErrorCode.MEDIA_PROCESSING_FAILED,
                user_message="pyttsx3 is not installed for local text-to-speech.",
                remediation="Install pyttsx3 from backend/requirements.txt.",
                retryable=False,
            ),
            status_code=500,
        ) from exc

    engine = pyttsx3.init()
    engine.save_to_file(text, str(dst))
    engine.runAndWait()
    if not dst.exists():
        raise EpinoAppException(
            EpinoError(
                code=EpinoErrorCode.MEDIA_PROCESSING_FAILED,
                user_message=f"Local TTS did not produce output file '{dst}'.",
                remediation="Verify Windows SAPI5 voice availability and folder write permission.",
                retryable=False,
            ),
            status_code=500,
        )
    return {"output_path": str(dst), "output_bytes": dst.stat().st_size}


def resolve_ffmpeg_binary() -> str | None:
    """Locate ffmpeg from system PATH or the project-local imageio-ffmpeg binary."""
    found = shutil.which("ffmpeg")
    if found:
        return found
    try:
        import imageio_ffmpeg

        exe = imageio_ffmpeg.get_ffmpeg_exe()
        return exe if Path(exe).exists() else None
    except Exception:
        return None


def run_ffmpeg_media_op(
    source_path: str,
    output_path: str,
    operation: str,
    start_sec: float | None = None,
    end_sec: float | None = None,
) -> dict[str, Any]:
    """Safe, parameterized FFmpeg runner (no raw shell string interpolation)."""
    ffmpeg_bin = resolve_ffmpeg_binary()
    if not ffmpeg_bin:
        raise EpinoAppException(
            EpinoError(
                code=EpinoErrorCode.MEDIA_PROCESSING_FAILED,
                user_message="FFmpeg binary is not available.",
                remediation="Install FFmpeg on PATH or 'imageio-ffmpeg' in backend/.venv.",
                retryable=False,
            ),
            status_code=503,
        )

    src = validate_authorized_path(source_path, require_write=False)
    dst_parent = validate_authorized_path(str(Path(output_path).parent), require_write=True)
    dst = dst_parent / Path(output_path).name

    cmd = [ffmpeg_bin, "-y"]
    if operation == "trim":
        if start_sec is not None:
            cmd.extend(["-ss", str(max(0.0, start_sec))])
        if end_sec is not None:
            cmd.extend(["-to", str(max(0.0, end_sec))])
        cmd.extend(["-i", str(src), "-c", "copy", str(dst)])
    elif operation == "extract_audio":
        cmd.extend(["-i", str(src), "-vn", str(dst)])
    elif operation == "convert":
        cmd.extend(["-i", str(src), str(dst)])
    else:
        raise EpinoAppException(
            EpinoError(
                code=EpinoErrorCode.MEDIA_PROCESSING_FAILED,
                user_message=f"Unsupported FFmpeg operation '{operation}'.",
                remediation="Allowed operations: trim, extract_audio, convert.",
                retryable=False,
            ),
            status_code=400,
        )

    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise EpinoAppException(
            EpinoError(
                code=EpinoErrorCode.MEDIA_PROCESSING_FAILED,
                user_message=f"FFmpeg failed while processing '{src.name}'.",
                remediation=proc.stderr[-400:] if proc.stderr else "Check input media format.",
                retryable=False,
            ),
            status_code=500,
        )
    return {"source_path": str(src), "output_path": str(dst), "output_bytes": dst.stat().st_size}
