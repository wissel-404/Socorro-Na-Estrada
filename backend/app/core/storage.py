"""Guarda ficheiros no disco do servidor (H01).

O tipo é verificado pelo conteúdo, não pelo nome, e o nome guardado é aleatório.
Assim o cliente não escolhe o caminho nem consegue disfarçar um ficheiro.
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
    """Guarda um PDF, JPEG ou PNG e devolve a referência."""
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
