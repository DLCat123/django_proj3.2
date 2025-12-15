from django import forms
from .models import Posts

INPUT_CLASSES = "w-full py-4 px-6 rounded-xl border"

class createUserPosts(forms.ModelForm):
    class Meta:
        model = Posts
        fields = ['title', 'description', 'image', 'author']
        
        widgets = {
            'title': forms.TextInput(attrs={
                'class': INPUT_CLASSES
            }),
            
            'description': forms.Textarea(attrs={
                'class': INPUT_CLASSES
            }),
            
            'image': forms.FilesInput(attrs={
                'class': INPUT_CLASSES
            }),
            
            'author': forms.TextInput(attrs={
                'class': INPUT_CLASSES
            })
        }
        