# 🎬 Movie Ticket Booking API (Django + DRF + JWT + Swagger)

## Tech
- Python, Django, Django REST Framework
- JWT (djangorestframework-simplejwt)
- Swagger docs via drf-yasg

## Quickstart
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open Swagger: http://127.0.0.1:8000/swagger/

## Endpoints
- `POST /signup/`
- `POST /login/` → returns `{refresh, access}`
- `GET /movies/`
- `GET /movies/<id>/shows/`
- `POST /shows/<id>/book/`  (JWT required; body: `{ "seat_number": <int> }`)
- `POST /bookings/<id>/cancel/` (JWT required; only own bookings)
- `GET /my-bookings/` (JWT required)

### Auth header
`Authorization: Bearer <access_token>`

## Seed sample data
Create a superuser (optional):
```bash
python manage.py createsuperuser
```
Add sample movies/shows in Django admin or via shell:
```bash
python manage.py shell
```
```python
from booking.models import Movie, Show
from django.utils import timezone
m = Movie.objects.create(title="Interstellar", duration_minutes=169)
from datetime import timedelta
Show.objects.create(movie=m, screen_name="Screen 1", date_time=timezone.now()+timedelta(days=1), total_seats=50)
```

## Notes
- Prevents double-booking and overbooking.
- Cancelling sets status to `cancelled` (seat becomes available).
- Swagger includes JWT Bearer scheme.
