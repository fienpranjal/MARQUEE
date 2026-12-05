# 🎬 Marquee — Movie Ticket Booking System

A full-stack movie ticket booking web app built with Flask.

## Features

- Browse and search movies
- Filter the catalogue by genre, title, or rating
- View shows by theatre
- Select up to 8 seats per booking
- Review a booking and simulate checkout (no payment gateway or card collection)
- View and print confirmed QR-code tickets
- Book, reschedule, and cancel tickets
- Waitlist with email notification on seat availability
- Admin panel to manage movies, theatres, and shows
- TMDB API integration for movie data
- Dark cinematic UI

## Tech Stack

- **Backend** — Flask, SQLAlchemy, Flask-Migrate, Flask-Login
- **Database** — SQLite (dev)
- **Email** — Flask-Mail (Gmail SMTP)
- **Payments** — Demo-only simulated confirmation; no real payment gateway is connected
- **UI** — Bootstrap 5, custom dark theme

## Setup

```bash
# 1. Clone the repo
git clone https://github.com/your-username/marquee.git
cd marquee

# 2. Create and activate virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create .env file
cp .env.example .env
# Fill in your keys in .env

# 5. Run the app
python run.py
```

## Environment Variables

Create a `.env` file with:

```
SECRET_KEY=your-secret-key
DATABASE_URL=sqlite:///marquee.db
TMDB_API_KEY=your-tmdb-api-key
STRIPE_SECRET_KEY=your-stripe-secret-key
STRIPE_PUBLISHABLE_KEY=your-stripe-publishable-key
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password
MAIL_DEFAULT_SENDER=your-email@gmail.com
```

On Render, the configured start command applies pending database migrations before starting Gunicorn.

## Admin Setup

After registering, run:

```bash
python make_admin.py
```
