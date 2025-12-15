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
    