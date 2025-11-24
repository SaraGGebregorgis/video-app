from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),#homepage
    path('add/', views.add, name='add_video'),#add new video page
    path('video_list/', views.video_list, name='video_list'),#page that list all video
    #new detail page
    path('video/<int:video_id>/', views.video_detail, name='video_detail'),

]