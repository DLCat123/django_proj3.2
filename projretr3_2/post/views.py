from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView, CreateView, View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from .models import Song, Album, Posts, Artist
from django.contrib.auth.decorators import login_required
from . import api
from django.contrib.auth.forms import UserCreationForm
from django.urls import reverse_lazy, reverse
from django.contrib import messages
from .api import save_artist_album_to_database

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
    fields = ['song_title', 'artist', 'album', 'audio_file', 'duration', 'spotify_id', 'track_number']
    
    success_url = '/'

class CreateAlbum(LoginRequiredMixin, CreateView):
    model = Album
    template_name = 'albums/create.html'
    fields = ['album_title', 'album_cover', 'artist', 'spotify_id', 'release_date']
    
    success_url = '/'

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
    results = api.search_album(query)
    return JsonResponse(results, safe=False, json_dumps_params={'indent': 2})

class ArtistListView(ListView):
    model = Artist
    template_name = 'artists/main.html'
    context_object_name = 'artists'

class ArtistDetailView(DetailView):
    model = Artist
    template_name = 'artists/detail.html'
    context_object_name = 'artist'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Add albums and songs to the context
        context['albums'] = self.object.album_set.all()
        # Alternatively, if you want all songs by this artist:
        context['songs'] = self.object.song_set.all()
        return context

class CreateArtist(LoginRequiredMixin, CreateView):
    model = Artist
    template_name = 'artists/create.html'
    fields = ['name', 'spotify_id', 'image_url', 'genres']
    
    success_url = '/'

    def form_valid(self, form):
        # Artist typically isn't linked to a user, but if it is:
        # object = form.save(commit=False)
        # object.author = self.request.user 
        # object.save()
        return super().form_valid(form)

class AddArtistFromSpotifyView(View):
    def get(self, request):
        return render(request, 'artists/add_from_spotify.html')

    def post(self, request):
        artist_name = request.POST.get('artist_name')
        if artist_name:
            # Trigger the import
            try:
                success = save_artist_album_to_database(artist_name)
                if success:
                    # Try to find the artist to redirect to their detail page
                    artist = Artist.objects.filter(name__icontains=artist_name).first()
                    if artist:
                         return redirect('post:artist-detail', pk=artist.pk)
                    return redirect('post:main')
                else:
                    return render(request, 'artists/add_from_spotify.html', {'error': f"Could not find artist '{artist_name}' on Spotify."})
            except Exception as e:
                return render(request, 'artists/add_from_spotify.html', {'error': f"An error occurred: {e}"})
        return redirect('post:main')
