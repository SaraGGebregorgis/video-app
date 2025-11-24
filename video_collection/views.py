from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.db.models.functions import Lower
from .forms import VideoForm, SearchForm
from .models import Video

def home(request):
    # Display the homepage with the app name
    app_name = 'Makeup tutorial Videos'
    return render(request, 'video_collection/home.html', {'app_name': app_name})

def add(request): #handle form submission to add a new video
    if request.method == 'POST':
        new_video_form = VideoForm(request.POST)
        if new_video_form.is_valid():
            try:#try saving the video to the database
                new_video_form.save()
                return redirect('video_list')
                #messages.info(request, 'New video saved!')
            except ValidationError: #raised by model validationbad YouTube URL
                messages.warning(request, 'Invalid YouTube URL')
            except IntegrityError:  #hgappens if video_id is duplicate unique constraint
                messages.warning(request, 'You already added that video')

        
        #form invalid or an error occurred
        messages.warning(request, 'Please check the data entered.')
        return render(request, 'video_collection/add.html', {'new_video_form': new_video_form})
    
    #GET request show empty form
    new_video_form = VideoForm()
    return render(request, 'video_collection/add.html', {'new_video_form': new_video_form})

def video_list(request):

    search_form = SearchForm(request.GET) #load search form with GET dat

     #if the search form is filled correctly, filter videos by name
    if search_form.is_valid():
        search_term = search_form.cleaned_data['search_term']
        videos = Video.objects.filter(name__icontains=search_term).order_by(Lower('name'))

    else: #form is not filled in or this is the first time the user sees the page
        search_form = SearchForm
        videos = Video.objects.order_by(Lower('name'))

     #and ofc render the list of videos and the search form
    return render(request, 'video_collection/video_list.html', {'videos': videos, 'search_form': search_form})

from django.shortcuts import render, redirect, get_object_or_404

def video_detail(request, video_id):
    """
    Display details for a single video.
    Uses get_object_or_404 so invalid IDs return a 404 error page.
    """
    video = get_object_or_404(Video, pk=video_id)
    return render(request, 'video_collection/video_detail.html', {'video': video})