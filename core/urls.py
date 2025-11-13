from django.urls import path

from .import views

urlpatterns = [
    path('', views.index, name='index'),  
    path('about/', views.about, name='about'),
    path('contact/', views.contact_view, name='contact'),
    path('grievance/', views.grievance, name='grievance'), 
    path('status/', views.status, name='status'),
    path('check_status', views.check_status, name='check_status'),
    
]