from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import Music, Playlist
import json

def music_list(request):
    songs = Music.objects.all().order_by('-uploaded_at')
    playlists = Playlist.objects.all()
    
    context = {
        'songs': songs,
        'playlists': playlists,
        'total_songs': songs.count(),
    }
    return render(request, 'music/list.html', context)

def music_player(request, song_id=None):
    songs = Music.objects.all().order_by('-uploaded_at')
    current_song = None
    
    if song_id:
        current_song = get_object_or_404(Music, id=song_id)
    elif songs.exists():
        current_song = songs.first()
    
    context = {
        'songs': songs,
        'current_song': current_song,
        'playlists': Playlist.objects.all(),
    }
    return render(request, 'music/player.html', context)

def track_detail(request, song_id):
    song = get_object_or_404(Music, id=song_id)
    
    related_songs = Music.objects.filter(
        models.Q(artist=song.artist) | models.Q(album=song.album)
    ).exclude(id=song.id)[:10]
    
    context = {
        'song': song,
        'related_songs': related_songs,
        'playlists': Playlist.objects.all(),
    }
    return render(request, 'music/detail.html', context)

@require_POST
def increment_play(request):
    try:
        data = json.loads(request.body)
        song_id = data.get('song_id')
        song = get_object_or_404(Music, id=song_id)
        song.increment_play_count()
        return JsonResponse({
            'success': True,
            'play_count': song.play_count
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)

def playlist_view(request, playlist_id):
    playlist = get_object_or_404(Playlist, id=playlist_id)
    return render(request, 'music/playlist.html', {
        'playlist': playlist,
        'songs': playlist.songs.all(),
    })