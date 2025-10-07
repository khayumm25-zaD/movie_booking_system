from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth.models import User
from django.db import transaction
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from .models import Movie, Show, Booking
from .serializers import UserSerializer, MovieSerializer, ShowSerializer, BookingSerializer

# Signup
class SignupView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer

# Login (returns JWT pair)
class LoginView(APIView):
    def post(self, request):
        from django.contrib.auth import authenticate
        user = authenticate(username=request.data.get("username"), password=request.data.get("password"))
        if user:
            refresh = RefreshToken.for_user(user)
            return Response({"refresh": str(refresh), "access": str(refresh.access_token)})
        return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)

class MovieListView(generics.ListAPIView):
    queryset = Movie.objects.all()
    serializer_class = MovieSerializer

class MovieShowsView(generics.ListAPIView):
    serializer_class = ShowSerializer
    def get_queryset(self):
        return Show.objects.filter(movie_id=self.kwargs["id"])

class BookSeatView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, id):
        try:
            seat_number = int(request.data.get("seat_number"))
        except (TypeError, ValueError):
            return Response({"error": "seat_number must be an integer"}, status=400)

        show = Show.objects.select_for_update().get(id=id)

        # Validate seat range
        if seat_number < 1 or seat_number > show.total_seats:
            return Response({"error": f"seat_number must be between 1 and {show.total_seats}"}, status=400)

        # Prevent double-booking & overbooking
        if Booking.objects.filter(show=show, seat_number=seat_number, status="booked").exists():
            return Response({"error": "Seat already booked"}, status=400)

        booked_count = Booking.objects.filter(show=show, status="booked").count()
        if booked_count >= show.total_seats:
            return Response({"error": "Show full"}, status=400)

        booking = Booking.objects.create(user=request.user, show=show, seat_number=seat_number)
        return Response(BookingSerializer(booking).data, status=201)

class CancelBookingView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, id):
        try:
            booking = Booking.objects.get(id=id, user=request.user)
        except Booking.DoesNotExist:
            return Response({"error": "Booking not found or not owned by you"}, status=404)
        booking.status = "cancelled"
        booking.save()
        return Response({"message": "Booking cancelled"})

class MyBookingsView(generics.ListAPIView):
    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]
    def get_queryset(self):
        return Booking.objects.filter(user=self.request.user).order_by("-created_at")
