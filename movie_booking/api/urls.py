from django.urls import path
from . import views

urlpatterns = [
    path('signup/', views.signup),
    path('login/', views.login),
    path('movies/', views.MovieListView.as_view()),
    path('movies/<int:movie_id>/shows/', views.MovieShowsView.as_view()),
    path('shows/<int:show_id>/book/', views.book_seat),
    path('bookings/<int:booking_id>/cancel/', views.cancel_booking),
    path('my-bookings/', views.my_bookings),
]