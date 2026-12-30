import mimetypes
import os
import re

from django.conf import settings
from django.core.exceptions import SuspiciousFileOperation
from django.http import FileResponse, Http404, HttpResponse, StreamingHttpResponse
from django.utils._os import safe_join
from rest_framework.throttling import ScopedRateThrottle
from rest_framework_simplejwt.views import TokenObtainPairView


class AuthTokenView(TokenObtainPairView):
    """Вход по логину и паролю с ограничением числа попыток."""
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"


def frontend(request):
    """Отдаёт единственный HTML-файл фронта как есть."""
    return FileResponse(open(settings.BASE_DIR / "frontend" / "index.html", "rb"),
                        content_type="text/html; charset=utf-8")


def _chunks(file, length, size=64 * 1024):
    with file:
        while length > 0:
            data = file.read(min(size, length))
            if not data:
                return
            length -= len(data)
            yield data


def media(request, path):
    """Отдаёт загруженные файлы с поддержкой Range.

    Без Range музыку нельзя перемотать, а Safari и iPhone вообще не играют её.
    """
    try:
        full = safe_join(settings.MEDIA_ROOT, path)
    except SuspiciousFileOperation:
        raise Http404
    if not os.path.isfile(full):
        raise Http404

    size = os.path.getsize(full)
    content_type = mimetypes.guess_type(full)[0] or "application/octet-stream"
    match = re.fullmatch(r"bytes=(\d*)-(\d*)", request.headers.get("Range", ""))

    if match and any(match.groups()):
        first, last = match.groups()
        if first:
            start, end = int(first), min(int(last or size - 1), size - 1)
        else:
            start, end = max(size - int(last), 0), size - 1
        if start >= size or start > end:
            return HttpResponse(status=416, headers={"Content-Range": f"bytes */{size}"})
        file = open(full, "rb")
        file.seek(start)
        response = StreamingHttpResponse(_chunks(file, end - start + 1),
                                         status=206, content_type=content_type)
        response["Content-Range"] = f"bytes {start}-{end}/{size}"
        response["Content-Length"] = end - start + 1
    else:
        response = FileResponse(open(full, "rb"), content_type=content_type)
    response["Accept-Ranges"] = "bytes"
    return response
