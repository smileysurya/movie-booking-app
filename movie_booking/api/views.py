from rest_framework import status, generics
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from django.db import transaction
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from .models import Movie, Show, Booking
from .serializers import UserSerializer, MovieSerializer, ShowSerializer, BookingSerializer


# Signup endpoint
@swagger_auto_schema(
    method='post',
    request_body=openapi.Schema(
        type=openapi.TYPE_OBJECT,
        required=['username', 'password'],
        properties={
            'username': openapi.Schema(type=openapi.TYPE_STRING, description='Username'),
            'password': openapi.Schema(type=openapi.TYPE_STRING, description='Password'),
            'email': openapi.Schema(type=openapi.TYPE_STRING, description='Email address'),
        },
    ),
    responses={
        201: openapi.Response('User created successfully', UserSerializer),
        400: 'Bad Request'
    },
    operation_description="Register a new user"
)
@api_view(['POST'])
@permission_classes([AllowAny])
def signup(request):
    serializer = UserSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# Login endpoint
@swagger_auto_schema(
    method='post',
    request_body=openapi.Schema(
        type=openapi.TYPE_OBJECT,
        required=['username', 'password'],
        properties={
            'username': openapi.Schema(type=openapi.TYPE_STRING, description='Username'),
            'password': openapi.Schema(type=openapi.TYPE_STRING, description='Password'),
        },
    ),
    responses={
        200: openapi.Response(
            'Login successful',
            openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    'refresh': openapi.Schema(type=openapi.TYPE_STRING, description='Refresh token'),
                    'access': openapi.Schema(type=openapi.TYPE_STRING, description='Access token'),
                }
            )
        ),
        401: 'Invalid credentials'
    },
    operation_description="Authenticate user and return JWT tokens"
)
@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    username = request.data.get('username')
    password = request.data.get('password')
    user = authenticate(username=username, password=password)
    
    if user:
        refresh = RefreshToken.for_user(user)
        return Response({
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        })
    return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)


# List all movies
class MovieListView(generics.ListAPIView):
    queryset = Movie.objects.all()
    serializer_class = MovieSerializer
    permission_classes = [AllowAny]
    
    @swagger_auto_schema(
        operation_description="Get list of all movies",
        responses={200: MovieSerializer(many=True)}
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


# List shows for a specific movie
class MovieShowsView(generics.ListAPIView):
    serializer_class = ShowSerializer
    permission_classes = [AllowAny]
    
    @swagger_auto_schema(
        operation_description="Get all shows for a specific movie",
        responses={200: ShowSerializer(many=True)}
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
    
    def get_queryset(self):
        movie_id = self.kwargs['movie_id']
        return Show.objects.filter(movie_id=movie_id)


# Book a seat
@swagger_auto_schema(
    method='post',
    request_body=openapi.Schema(
        type=openapi.TYPE_OBJECT,
        required=['seat_number'],
        properties={
            'seat_number': openapi.Schema(
                type=openapi.TYPE_INTEGER, 
                description='Seat number to book (must be between 1 and total_seats)'
            ),
        },
    ),
    responses={
        201: openapi.Response('Seat booked successfully', BookingSerializer),
        400: 'Bad Request - Seat already booked or invalid seat number',
        404: 'Show not found',
        401: 'Authentication required'
    },
    operation_description="Book a seat for a specific show. Requires JWT authentication.",
    security=[{'Bearer': []}]
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def book_seat(request, show_id):
    seat_number = request.data.get('seat_number')
    
    try:
        show = Show.objects.get(id=show_id)
    except Show.DoesNotExist:
        return Response({'error': 'Show not found'}, status=status.HTTP_404_NOT_FOUND)
    
    # Validation
    if not seat_number or seat_number < 1 or seat_number > show.total_seats:
        return Response(
            {'error': f'Invalid seat number. Must be between 1 and {show.total_seats}'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Check if seat is already booked with transaction for thread safety
    with transaction.atomic():
        existing = Booking.objects.filter(
            show=show, 
            seat_number=seat_number, 
            status='booked'
        ).exists()
        
        if existing:
            return Response(
                {'error': 'Seat already booked'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check if show is full
        booked_count = Booking.objects.filter(show=show, status='booked').count()
        if booked_count >= show.total_seats:
            return Response(
                {'error': 'Show is fully booked'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        booking = Booking.objects.create(
            user=request.user,
            show=show,
            seat_number=seat_number,
            status='booked'
        )
    
    serializer = BookingSerializer(booking)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


# Cancel a booking
@swagger_auto_schema(
    method='post',
    responses={
        200: openapi.Response(
            'Booking cancelled successfully',
            openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    'message': openapi.Schema(type=openapi.TYPE_STRING)
                }
            )
        ),
        400: 'Booking already cancelled',
        404: 'Booking not found or does not belong to user',
        401: 'Authentication required'
    },
    operation_description="Cancel a booking. Users can only cancel their own bookings.",
    security=[{'Bearer': []}]
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def cancel_booking(request, booking_id):
    try:
        booking = Booking.objects.get(id=booking_id, user=request.user)
    except Booking.DoesNotExist:
        return Response(
            {'error': 'Booking not found or you do not have permission to cancel this booking'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    
    if booking.status == 'cancelled':
        return Response(
            {'error': 'Booking already cancelled'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    booking.status = 'cancelled'
    booking.save()
    
    return Response({'message': 'Booking cancelled successfully'})


# Get all bookings for logged-in user
@swagger_auto_schema(
    method='get',
    responses={
        200: openapi.Response('List of user bookings', BookingSerializer(many=True)),
        401: 'Authentication required'
    },
    operation_description="Get all bookings for the currently authenticated user",
    security=[{'Bearer': []}]
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_bookings(request):
    bookings = Booking.objects.filter(user=request.user).order_by('-created_at')
    serializer = BookingSerializer(bookings, many=True)
    return Response(serializer.data)