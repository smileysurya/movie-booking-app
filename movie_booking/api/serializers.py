from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Movie, Show, Booking

class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = ['username', 'password', 'email']
    
    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        return user

class MovieSerializer(serializers.ModelSerializer):
    class Meta:
        model = Movie
        fields = '__all__'

class ShowSerializer(serializers.ModelSerializer):
    movie_title = serializers.CharField(source='movie.title', read_only=True)
    available_seats = serializers.SerializerMethodField()
    
    class Meta:
        model = Show
        fields = '__all__'
    
    def get_available_seats(self, obj):
        booked = Booking.objects.filter(show=obj, status='booked').count()
        return obj.total_seats - booked

class BookingSerializer(serializers.ModelSerializer):
    show_details = ShowSerializer(source='show', read_only=True)
    
    class Meta:
        model = Booking
        fields = '__all__'
        read_only_fields = ['user', 'created_at']