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

from django.db import models

# Create your models here.
class Song(models.Model):
    song_title = models.CharField(max_length=200)
    artist = models.CharField(max_length=200)
    album = models.ForeignKey('Album', on_delete=models.CASCADE)
    audio_file = models.FileField(upload_to='audio_files/', blank=True, null=True)
    duration = models.CharField(max_length=20, default="0:00")
    song_cover = models.ImageField(upload_to='song_covers/', blank=True, null=True)

    def __str__(self):
        return self.song_title

class Album(models.Model):
    album_title = models.CharField(max_length=200)
    album_cover = models.ImageField(upload_to='album_covers/')
    album_description = models.TextField()

    def __str__(self):
        return self.album_title

    