from django.contrib.auth.models import User
from django.db import models

# Create your models here.
class Posts(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    image = models.ImageField(upload_to='post_images', blank=True, null=True)
    author = models.ForeignKey(
        User, 
        on_delete = models.CASCADE,
        null=True
    )
    
    def __str__(self):
        return self.title[0:100]

# Create your models here.
class Artist(models.Model):
    name = models.CharField(max_length=200)
    spotify_id = models.CharField(max_length=100, unique=True)
    image_url = models.URLField(max_length=500, blank=True, null=True)
    genres = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return self.name

class Song(models.Model):
    song_title = models.CharField(max_length=200)
    artist = models.ForeignKey('Artist', on_delete=models.CASCADE)
    album = models.ForeignKey('Album', on_delete=models.CASCADE)
    spotify_id = models.CharField(max_length=100, unique=True) 
    preview_url = models.URLField(max_length=500, blank=True, null=True)
    audio_file = models.FileField(upload_to='audio_files/', blank=True, null=True)
    duration = models.CharField(max_length=20, default="0:00")
    track_number = models.IntegerField(default=1)
    
    def __str__(self):
        return self.song_title

class Album(models.Model):
    album_title = models.CharField(max_length=200)
    album_cover = models.ImageField(upload_to='album_covers/')
    artist = models.ForeignKey('Artist', on_delete=models.CASCADE)
    spotify_id = models.CharField(max_length=100, unique=True)
    release_date = models.DateField(blank=True, null=True)
    
    def __str__(self):
        return self.album_title