from django.contrib import admin
from django.urls import path
from django.conf.urls.static import static

from . import settings
from payment.views import payment

urlpatterns = [
    path('admin/', admin.site.urls),
    path("payment/", payment, name="payment"),

]


if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)