from urllib import parse
from django.db import models
from django.core.exceptions import ValidationError

class Video(models.Model):
    name = models.CharField(max_length=200) # title/name the user gives to the video
    url = models.CharField(max_length=400) #full YouTube URL entered by the user
    notes = models.TextField(blank=True, null=True)
    video_id = models.CharField(max_length=40, unique=True) #extracted YouTube video IDstored separately must be unique

    def save(self, *args, **kwargs):
        """
        in here!
        Custom save method to validate YouTube URLs
        and extract the video ID before saving.

        The rules enforced here match the assignment requirements:
            Only HTTPS URLs are allowed
            Only 'www.youtube.com' domain is accepted
             Only URLs pointing to the '/watch' page are valid
             A valid YouTube URL must include a '?v=' parameter
        """
        #extract the video id from youtube url

       # if not self.url.startswith('https://www.youtube.com/watch'):
        #raise ValidationError(f'Not a YouTube URL {self.url}')
        url_components = parse.urlparse(self.url)
        
        if url_components.scheme != 'https':  #check that the scheme is HTTPS
            raise ValidationError(f'Not a YouTube URL {self.url}')
        
        if url_components.netloc != 'www.youtube.com':  # Check that the domain is correct (www.youtube.com)
            raise ValidationError(f'Not a YouTube URL {self.url}')
        
        if url_components.path != '/watch':   #checks that the path is exactly /watch
            raise ValidationError(f'Not a YouTube URL {self.url}')

         #extract the query string (e.g. "v=12345")
        query_string = url_components.query
        if not query_string:
            raise ValidationError(f'Invalid YouTube URL {self.url}')
        parameters = parse.parse_qs(query_string, strict_parsing=True) #dicitionary, parse query parameters into a dictionary
        v_parameters_list = parameters.get('v') #return none if no key found
        if not v_parameters_list: #checking if None or empty list
            raise ValidationError(f'Invalid YouTube URL, missing parameters {self.url}')
        self.video_id = v_parameters_list[0] #string

        super().save(*args, **kwargs) #saves the model instance normally once validation is complete


    def __str__(self):
        """
        String representation of a Video object.
        Helps Django admin and debugging by showing key details.
        """
        return f'ID: {self.pk}, Name:{self.name}, URL: {self.url}, Video ID: {self.video_id}, Notes: {self.notes[:200]}'
    
