from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from . import views
from django.views.generic.base import TemplateView
urlpatterns = [
    path('', views.show_home, name='show_home'),
    path('about', views.show_about, name='show_about'),
    path('help', views.show_help, name='show_help'),
    path('contact', views.show_contact, name='show_contact'),
    path("signup/", views.registerUser, name='signup'),
    path('accounts/', include("django.contrib.auth.urls")),
    path("login/", TemplateView.as_view(template_name='registration/login.html')),
    path('accounts/', views.show_account, name='show_account')
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
