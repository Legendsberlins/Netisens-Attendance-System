from django.urls import path
from . import views

urlpatterns = [
    path('form/', views.index, name = 'index'),
    path('', views.login, name = 'login'),
    path('logout/', views.logout, name = 'logout'),
    path('database/', views.database, name = 'database')
]