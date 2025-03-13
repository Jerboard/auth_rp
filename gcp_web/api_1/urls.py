from django.contrib import admin
from django.urls import path, include
from django.conf.urls.static import static

from . import settings
from payment.views import payment

urlpatterns = [
    path('admin/', admin.site.urls),
    path("payment/", payment, name="payment"),
]