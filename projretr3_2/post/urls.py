from django.urls import path
from .views import PostDetailView, PostListView, CreatePost
from . import views

app_name = 'post'

urlpatterns = [
    path('', PostListView.as_view(), name="main"),
    path('<int:pk>/', PostDetailView.as_view(), name="detail"),
    path('create/', CreatePost.as_view(), name="create"),
]