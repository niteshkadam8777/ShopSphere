
from django.urls import path
from . import views
from django.shortcuts import render#new
urlpatterns=[
    path('login_',views.login_,name='login_'),
    path('register',views.register,name='register'),
    path('logout_',views.logout_,name='logout_'),
    path('profile',views.profile,name='profile'),



]