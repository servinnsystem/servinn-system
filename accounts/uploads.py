from uuid import uuid4
from django.conf import settings
from django.core.files.storage import FileSystemStorage


# Keep identity documents outside the publicly served media directory.
from django.utils.functional import LazyObject


class PrivateStorage(LazyObject):
    def _setup(self):
        if settings.SUPABASE_URL or settings.SUPABASE_SECRET_KEY:
            from .supabase_storage import SupabasePrivateStorage
            self._wrapped = SupabasePrivateStorage(
                settings.SUPABASE_URL, settings.SUPABASE_SECRET_KEY,
                settings.SUPABASE_STORAGE_BUCKET)
        else:
            self._wrapped = FileSystemStorage(location=settings.BASE_DIR / 'private_uploads')


private_storage = PrivateStorage()


def discard_uploads(paths):
    """Best-effort rollback must not hide the original form/storage failure."""
    import logging
    for path in paths:
        try:
            private_storage.delete(path)
        except Exception:
            logging.getLogger(__name__).warning('Upload rollback failed; storage cleanup is required.')


def save_upload(upload):
    path = private_storage.save(uuid4().hex, upload)
    return {
        'path': path,
        'name': upload.name,
        'content_type': upload.content_type or 'application/octet-stream',
    }
