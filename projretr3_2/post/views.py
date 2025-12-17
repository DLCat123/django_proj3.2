from django.shortcuts import render
from django.views.generic import ListView, DetailView,  CreateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from .models import Song, Album, Posts
from django.contrib.auth.decorators import login_required
from . import api
from django.contrib.auth.forms import UserCreationForm
from django.urls import reverse_lazy

# Create your views here.

class SignUpView(CreateView):
    form_class = UserCreationForm
    success_url = reverse_lazy('login')
    template_name = 'registration/register.html'


class SongListView(ListView):
    model = Song
    template_name = 'songs/main.html'

class SongDetailView(DetailView):
    model = Song
    template_name = 'songs/detail.html'

class AlbumListView(ListView):
    model = Album
    template_name = 'albums/main.html'

class AlbumDetailView(DetailView):
    model = Album
    template_name = 'albums/detail.html'

class CreateSong(LoginRequiredMixin, CreateView):
    model = Song
    template_name = 'songs/create.html'
    fields = ['song_title', 'artist', 'album', 'audio_file', 'duration', 'song_cover']
    
    success_url = '/'
    
    def form_valid(self, form):
        object = form.save(commit=False)
        object.author = self.request.user 
        object.save()
        
        return super().form_valid(form)

class CreateAlbum(LoginRequiredMixin, CreateView):
    model = Album
    template_name = 'albums/create.html'
    fields = ['album_title', 'album_cover', 'album_description']
    
    success_url = '/'
    
    def form_valid(self, form):
        object = form.save(commit=False)
        object.author = self.request.user 
        object.save()
        
        return super().form_valid(form)

class PostListView(ListView):
    model = Posts
    template_name = 'posts/main.html'

class PostDetailView(DetailView):
    model = Posts
    template_name = 'posts/detail.html'

class CreatePosts(LoginRequiredMixin, CreateView):
    model = Posts
    template_name = 'posts/create.html'
    fields = ['title', 'description', 'image']
    
    success_url = '/'
    
    def form_valid(self, form):
        object = form.save(commit=False)
        object.author = self.request.user 
        object.save()
        
        return super().form_valid(form)

def spotify_search_view(request):
    query = request.GET.get('q', 'Coldplay')
    results = api.search_spotify(query)
    return JsonResponse(results, safe=False, json_dumps_params={'indent': 2})
