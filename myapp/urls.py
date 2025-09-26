from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),              # page with search bar
    path('api/search/', views.search_books, name='search_books'),  # AJAX endpoint
]
