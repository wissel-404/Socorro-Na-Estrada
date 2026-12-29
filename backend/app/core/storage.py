"""File storage on the server's disk (H01).

The type is checked by content, not by name, and the stored name is random,
so a client can neither choose a path nor disguise a file.
"""

import uuid
from pathlib import Path

from fastapi import UploadFile

from app.core.config import settings
from app.core.errors import AppError

_SIGNATURES = {
    b"%PDF-": ".pdf",
    b"\xff\xd8\xff": ".jpg",
    b"\x89PNG\r\n\x1a\n": ".png",
}


def save_file(file: UploadFile) -> str:
    """Store a PDF, JPEG or PNG and return its reference."""
    limit = settings.max_upload_mb * 1024 * 1024
    content = file.file.read(limit + 1)
    if len(content) > limit:
        raise AppError(413, f"O ficheiro passa de {settings.max_upload_mb} MB.")

    extension = next(
        (ext for magic, ext in _SIGNATURES.items() if content.startswith(magic)), None
    )
    if extension is None:
        raise AppError(
            415, "Só são aceites ficheiros PDF, JPEG ou PNG.", "unsupported_file"
        )

    folder = Path(settings.upload_dir)
    folder.mkdir(parents=True, exist_ok=True)
    reference = f"{uuid.uuid4().hex}{extension}"
    (folder / reference).write_bytes(content)
    return reference
