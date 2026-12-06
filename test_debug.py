import traceback, sys

try:
    from app import create_app
    app = create_app()
    with app.app_context():
        print("app ok")
        from app.models.booking import Booking
        from app.models.show import Show
        from app.models.seat import Seat

        print("total shows:", Show.query.count())
        print("total seats:", Seat.query.count())
        print("total bookings:", Booking.query.count())

        s = Show.query.first()
        if s:
            print("show price:", s.price, "prime:", s.price_prime, "premium:", s.price_premium)
            seat = Seat.query.filter_by(show_id=s.id).first()
            if seat:
                print("seat category:", repr(seat.category))
                print("seat_price:", s.seat_price(seat.category))

        b = Booking.query.first()
        if b:
            print("booking id:", b.id, "status:", b.status)
            print("seat_labels:", b.seat_labels())

        # simulate admin dashboard
        from app.models.movie import Movie
        from app.models.theatre import Theatre
        from app.models.user import User
        stats = {
            'movies': Movie.query.count(),
            'theatres': Theatre.query.count(),
            'shows': Show.query.count(),
            'users': User.query.count(),
            'bookings': Booking.query.count(),
        }
        print("stats:", stats)

except Exception:
    traceback.print_exc()
