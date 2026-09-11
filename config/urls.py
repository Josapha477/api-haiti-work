from django.contrib import admin
from django.urls import path, include
from config import settings
from django.conf.urls.static import static


VERSION = "v1"

urlpatterns = [
    path("admin/", admin.site.urls),
    path(f"api/{VERSION}/", include("api.urls")),
    path(f"api/{VERSION}/account/", include("account.urls")),
]


if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)