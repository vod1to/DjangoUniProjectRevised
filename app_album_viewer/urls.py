from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from . import views
urlpatterns = [
    path('', views.allAlbums, name='viewAll'),
    path('<str:pk>/songs/', views.trackList, name='songsList'),
    path('<str:pk>/<slug:slug>/', views.viewDetails, name='details'),
    path('editView', views.EditView, name='editView'),
    path('editView/delete/<str:pk>/<slug:slug>/',
         views.deleteAlbum, name='deleteAlbum'),
    path('editView/add', views.addAlbum, name='addAlbum'),
    path('editView/editAlbum/<str:pk>/<slug:slug>/',
         views.editAlbum, name='editAlbum'),
    path('editView/trackList/<str:pk>/<slug:slug>/',
         views.editTracklist, name="editTrack"),
    path('<str:pk>/<slug:slug>/reccomend/', views.Recommend, name='reccomend'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
