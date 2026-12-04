import logging
from uuid import uuid4

from app.core.config import settings
from app.core.exceptions import AppError

logger = logging.getLogger("helper.storage")

MAX_BYTES = 10 * 1024 * 1024
ALLOWED_CONTENT_TYPES = {
    "image/png": "png",
    "image/jpeg": "jpg",
    "image/jpg": "jpg",
    "image/webp": "webp",
    "image/gif": "gif",
    "application/zip": "zip",
    "application/x-zip-compressed": "zip",
    "application/vnd.rar": "rar",
    "application/x-rar-compressed": "rar",
    "application/octet-stream": None,  # só com extensão .rar/.zip no nome
}


def _disposition(content_type: str) -> str:
    if content_type.startswith("image/"):
        return "inline"
    return "attachment"


class StorageService:
    """Único ponto que fala com o Cloudflare R2 do Helper."""

    _shared_client = None

    def validate_upload(self, content_type: str, size: int, filename: str = "") -> tuple[str, str]:
        """Retorna (content_type normalizado, extensão)."""
        normalized = (content_type or "").split(";")[0].strip().lower()
        extension = ALLOWED_CONTENT_TYPES.get(normalized)
        lower_name = (filename or "").lower()
        if extension is None and normalized == "application/octet-stream":
            if lower_name.endswith(".zip"):
                extension = "zip"
                normalized = "application/zip"
            elif lower_name.endswith(".rar"):
                extension = "rar"
                normalized = "application/vnd.rar"
        if extension is None and lower_name.endswith(".rar"):
            extension = "rar"
            normalized = "application/vnd.rar"
        if extension is None:
            raise AppError(400, "Tipo de arquivo não permitido")
        if size < 1 or size > MAX_BYTES:
            raise AppError(400, "Tamanho de arquivo inválido (máx. 10 MB)")
        return normalized, extension

    def _client(self):
        if not settings.R2_BUCKET or not settings.R2_ENDPOINT or not settings.R2_ACCESS_KEY_ID:
            raise AppError(503, "Armazenamento não configurado")
        if StorageService._shared_client is not None:
            return StorageService._shared_client
        import boto3

        StorageService._shared_client = boto3.client(
            "s3",
            endpoint_url=settings.R2_ENDPOINT,
            aws_access_key_id=settings.R2_ACCESS_KEY_ID,
            aws_secret_access_key=settings.R2_SECRET_ACCESS_KEY,
            region_name="auto",
        )
        return StorageService._shared_client

    def upload_attachment(self, *, conversation_id: int, content_type: str, body: bytes, filename: str) -> tuple[str, str]:
        normalized, extension = self.validate_upload(content_type, len(body), filename)
        key = f"attachments/{conversation_id}/{uuid4().hex}.{extension}"
        self._client().put_object(
            Bucket=settings.R2_BUCKET,
            Key=key,
            Body=body,
            ContentType=normalized,
            ContentDisposition=_disposition(normalized),
        )
        logger.info("anexo gravado conversation_id=%s key=%s", conversation_id, key)
        return key, normalized

    def presign_get(self, key: str, content_type: str | None = None, expires_in: int = 300) -> str:
        ctype = content_type or "application/octet-stream"
        return self._client().generate_presigned_url(
            "get_object",
            Params={
                "Bucket": settings.R2_BUCKET,
                "Key": key,
                "ResponseContentType": ctype,
                "ResponseContentDisposition": _disposition(ctype),
            },
            ExpiresIn=expires_in,
        )
