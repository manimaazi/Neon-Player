from django.urls import path
from django.views.generic import RedirectView
from . import views

app_name = 'Player'

urlpatterns = [
    path('', RedirectView.as_view(url='player/', permanent=False), name='index'),
    path('player/', views.music_player, name='player'),
    path('player/<int:song_id>/', views.music_player, name='player_song'),
    path('track/<int:song_id>/', views.track_detail, name='detail'),
    path('api/play/', views.increment_play, name='increment_play'),
    path('playlist/<int:playlist_id>/', views.playlist_view, name='playlist'),
]