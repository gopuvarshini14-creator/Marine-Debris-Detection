"""
Storage abstraction. Defaults to local filesystem (zero-config).
If USE_S3=true and AWS credentials are set, files are additionally
uploaded to S3 and the S3 URL is used for external access.
This lets the rest of the codebase stay storage-agnostic.
"""
import os
import shutil
import uuid
from app.config import settings


def save_upload(file_obj, subdir: str) -> str:
    """Save an incoming UploadFile-like object to local storage, return the local path."""
    ext = os.path.splitext(file_obj.filename)[1]
    unique_name = f"{uuid.uuid4().hex}{ext}"
    target_dir = os.path.join(settings.STORAGE_DIR, subdir)
    os.makedirs(target_dir, exist_ok=True)
    target_path = os.path.join(target_dir, unique_name)
    with open(target_path, "wb") as out_file:
        shutil.copyfileobj(file_obj.file, out_file)

    if settings.USE_S3:
        _upload_to_s3(target_path, f"{subdir}/{unique_name}")

    return target_path


def _upload_to_s3(local_path: str, s3_key: str) -> str:
    """Best-effort S3 upload. Requires boto3 + valid credentials in env."""
    try:
        import boto3
        s3 = boto3.client(
            "s3",
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_REGION,
        )
        s3.upload_file(local_path, settings.AWS_BUCKET_NAME, s3_key)
        return f"https://{settings.AWS_BUCKET_NAME}.s3.{settings.AWS_REGION}.amazonaws.com/{s3_key}"
    except Exception as e:
        # Non-fatal: local copy still exists and app continues to function.
        print(f"[storage] S3 upload skipped/failed: {e}")
        return ""
