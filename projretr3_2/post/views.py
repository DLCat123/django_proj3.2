from django.shortcuts import render
from django.views.generic import ListView, DetailView,  CreateView
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import Posts
from django.contrib.auth.decorators import login_required
# Create your views here.

class PostListView(ListView):
    model = Posts
    template_name = 'posts/main.html'
    
class PostDetailView(DetailView):
    model = Posts
    template_name = 'posts/detail.html'
    
class CreatePost(LoginRequiredMixin, CreateView):
    model = Posts
    template_name = 'posts/create.html'
    fields = ["title", "body", "author", "image"]
    

    success_url = "/"
    

    def form_valid(self, form):
        object = form.save(commit=False)
        object.author = self.request.user 
        object.save()
        
        return super().form_valid(form)
    

