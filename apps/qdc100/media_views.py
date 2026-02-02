"""
媒体文件视图 - 在生产环境中提供媒体文件
"""
import os
import mimetypes
from pathlib import Path
from django.conf import settings
from django.http import HttpResponse, Http404, FileResponse, HttpResponseNotFound
from django.views.decorators.http import etag


def get_media_file_etag(request, path):
    """生成媒体文件的 ETag"""
    full_path = Path(settings.MEDIA_ROOT) / path
    if full_path.exists():
        stat = full_path.stat()
        return f'"{stat.st_mtime}-{stat.st_size}"'
    return None


def serve_media_file(request, path):
    """
    提供媒体文件（在生产环境中使用）
    这个视图通过 WhiteNoise 缓存，性能较好
    """
    media_root = Path(settings.MEDIA_ROOT)
    full_path = media_root / path

    # 安全检查：确保路径在 MEDIA_ROOT 内
    try:
        full_path.resolve().relative_to(media_root.resolve())
    except (ValueError, RuntimeError):
        raise Http404("File not found")

    if not full_path.exists() or not full_path.is_file():
        raise Http404("File not found")

    # 获取 MIME 类型
    mime_type, encoding = mimetypes.guess_type(str(full_path))
    if mime_type is None:
        mime_type = 'application/octet-stream'

    # 使用 FileResponse 提供文件（支持大文件和范围请求）
    try:
        response = FileResponse(full_path.open('rb'), content_type=mime_type)
        response['Content-Disposition'] = f'inline; filename="{full_path.name}"'
        return response
    except Exception as e:
        raise Http404(f"Error serving file: {e}")


serve_media_file = etag(get_media_file_etag)(serve_media_file)