from django.db import models
from django.core.validators import FileExtensionValidator
from django.utils import timezone

class Music(models.Model):
    title = models.CharField(max_length=200)
    artist = models.CharField(max_length=200, blank=True)
    album = models.CharField(max_length=200, blank=True)
    genre = models.CharField(max_length=100, blank=True)
    
    audio_file = models.FileField(
        upload_to='music/',
        validators=[FileExtensionValidator(['mp3', 'wav', 'ogg', 'm4a'])]
    )
    
    cover_art = models.ImageField(
        upload_to='covers/',
        blank=True,
        null=True
    )
    
    duration = models.IntegerField(default=0)
    file_size = models.CharField(max_length=20, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    play_count = models.IntegerField(default=0)
    
    def __str__(self):
        return f"{self.title} - {self.artist}"
    
    def save(self, *args, **kwargs):
        if self.audio_file and not self.pk:
            self.extract_metadata()
        super().save(*args, **kwargs)
    
    def extract_metadata(self):
        try:
            from mutagen import File
            from mutagen.id3 import ID3, APIC
            import os
            
            audio_path = self.audio_file.path
            audio = File(audio_path)
            
            if audio:
                if hasattr(audio.info, 'length'):
                    self.duration = int(audio.info.length)
                
                if hasattr(audio, 'tags'):
                    tags = audio.tags
                    
                    if 'TIT2' in tags:
                        self.title = str(tags['TIT2'])
                    if 'TPE1' in tags:
                        self.artist = str(tags['TPE1'])
                    if 'TALB' in tags:
                        self.album = str(tags['TALB'])
                    if 'TCON' in tags:
                        self.genre = str(tags['TCON'])
                    
                    if isinstance(tags, ID3):
                        apic_frames = tags.getall('APIC')
                        if apic_frames:
                            from django.core.files.base import ContentFile
                            import io
                            
                            picture = apic_frames[0]
                            image_data = picture.data
                            mime_type = picture.mime
                            
                            ext = mime_type.split('/')[-1]
                            if ext == 'jpeg':
                                ext = 'jpg'
                            
                            filename = f"{self.title or 'track'}_cover.{ext}"
                            self.cover_art.save(
                                filename,
                                ContentFile(image_data),
                                save=False
                            )
            
            if os.path.exists(audio_path):
                size_bytes = os.path.getsize(audio_path)
                self.file_size = self.format_size(size_bytes)
                
        except Exception as e:
            print(f"Error extracting metadata: {e}")
    
    def format_size(self, bytes):
        for unit in ['B', 'KB', 'MB', 'GB']:
            if bytes < 1024.0:
                return f"{bytes:.1f} {unit}"
            bytes /= 1024.0
        return f"{bytes:.1f} TB"
    
    def get_duration_formatted(self):
        minutes = self.duration // 60
        seconds = self.duration % 60
        return f"{minutes:02d}:{seconds:02d}"
    
    def increment_play_count(self):
        self.play_count += 1
        self.save(update_fields=['play_count'])
    
    class Meta:
        ordering = ['-uploaded_at']

class Playlist(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    songs = models.ManyToManyField(Music, related_name='playlists')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name
    
    def get_song_count(self):
        return self.songs.count()