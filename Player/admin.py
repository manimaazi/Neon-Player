# admin.py
from django.contrib import admin
from django.utils.html import format_html
from .models import Music, Playlist

@admin.register(Music)
class MusicAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'title', 'artist', 'album', 
        'get_duration', 'file_size', 'cover_preview',
        'play_count', 'uploaded_at'
    ]
    list_filter = ['genre', 'artist', 'uploaded_at']
    search_fields = ['title', 'artist', 'album']
    readonly_fields = ['duration', 'file_size', 'cover_preview', 'uploaded_at']
    
    fieldsets = (
        ('Track Information', {
            'fields': ('title', 'artist', 'album', 'genre')
        }),
        ('Audio File', {
            'fields': ('audio_file', 'duration', 'file_size')
        }),
        ('Album Art', {
            'fields': ('cover_art', 'cover_preview')
        }),
        ('Statistics', {
            'fields': ('play_count', 'uploaded_at')
        }),
    )
    
    def get_duration(self, obj):
        return obj.get_duration_formatted()
    get_duration.short_description = 'Duration'
    
    def cover_preview(self, obj):
        if obj.cover_art:
            return format_html(
                '<img src="{}" width="100" height="100" style="object-fit:cover; border-radius:8px;" />',
                obj.cover_art.url
            )
        return "No Cover"
    cover_preview.short_description = 'Cover Art'

@admin.register(Playlist)
class PlaylistAdmin(admin.ModelAdmin):
    list_display = ['name', 'get_song_count', 'created_at']
    filter_horizontal = ['songs']
    
    def get_song_count(self, obj):
        return obj.songs.count()
    get_song_count.short_description = 'Songs'