from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('callback/voice/', views.voice_callback, name='voice_callback'),
    path('callback/ussd/', views.ussd_callback, name='ussd_callback'),
    path('api/send-summary/', views.send_summary, name='send_summary'),
]
