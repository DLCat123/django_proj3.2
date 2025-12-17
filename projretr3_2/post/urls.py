from django.urls import path
from .views import SongDetailView, SongListView, CreateSong, CreateAlbum, AlbumListView, AlbumDetailView, PostListView, PostDetailView, ArtistListView, ArtistDetailView, CreateArtist, AddArtistFromSpotifyView
from . import views

app_name = 'post'

urlpatterns = [
    path('', ArtistListView.as_view(), name="main"),
    path('songs/', SongListView.as_view(), name="song_list"),
    path('<int:pk>/', SongDetailView.as_view(), name="detail"),
    path('create/', CreateSong.as_view(), name="create"),
    path('album/create/', CreateAlbum.as_view(), name="create_album"),
    path('album/', AlbumListView.as_view(), name="album"),
    path('album/<int:pk>/', AlbumDetailView.as_view(), name="album_detail"),
    path('post/', PostListView.as_view(), name="post"),
    path('api/search/', views.spotify_search_view, name="spotify_search"),
    path('artists/', ArtistListView.as_view(), name="artists"),
    path('artists/<int:pk>/', ArtistDetailView.as_view(), name="artist-detail"),
    path('artists/create/', CreateArtist.as_view(), name="create_artist"),
    path('artists/add-spotify/', AddArtistFromSpotifyView.as_view(), name="add_artist_spotify"),
]