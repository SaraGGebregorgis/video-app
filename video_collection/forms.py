from django import forms
from .models import Video

class VideoForm(forms.ModelForm):
    """
    This form is directly connected to the Video model (ModelForm),
    so Django will automatically generate the fields and handle validation
    """
    class Meta:
        model = Video
        fields = ['name', 'url', 'notes'] #fields to display in the form

class SearchForm(forms.Form):
    """
    A simple form with a single text field used on the video list page
    allows users to search videos by name case-insensitive
    """
    search_term = forms.CharField()