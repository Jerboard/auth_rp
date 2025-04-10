from django.contrib import admin
from django.urls import path, include


from .views import GetSettingView, NewPluginView, UpdatePluginView, AddUserView

urlpatterns = [
    path("get-config/", GetSettingView.as_view(), name="get-config"),
    path("add-plugin/", NewPluginView.as_view(), name="add-plugin"),
    path("update-plugin/", UpdatePluginView.as_view(), name="update-plugin"),
    path("add-user/", AddUserView.as_view(), name="add-user"),
]
