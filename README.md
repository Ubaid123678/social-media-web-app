# Pulse — Mini Social Media Platform

A full-stack social media app with **Django REST Framework** backend and **vanilla HTML/CSS/JS** frontend.

## Features
- 👤 User profiles with bio & avatar upload
- 📝 Create, delete posts (with optional images)
- ❤️ Like / unlike posts (live count)
- 💬 Comments per post (add / delete)
- 👥 Follow / unfollow users
- 🏠 Feed (All posts or Following-only)
- 🔍 Search users by username
- 🌙 Dark-mode glassmorphism design

## Quick Start

```bash
chmod +x start.sh
./start.sh
```

Then open **http://localhost:3000**

## Demo Accounts
All passwords: `pass1234`

| Username | Name         |
|----------|--------------|
| alice    | Alice Chen   |
| bob      | Bob Smith    |
| carol    | Carol Davis  |
| dave     | Dave Wilson  |
| eve      | Eve Martinez |

## Stack
| Layer    | Tech                         |
|----------|------------------------------|
| Backend  | Django 4 + DRF + Token Auth  |
| Database | SQLite                        |
| Frontend | HTML + Vanilla CSS + JS       |

## Manual Setup

```bash
# Backend
cd backend
pip3 install -r requirements.txt
python3 manage.py migrate
python3 seed.py           # loads demo data
python3 manage.py runserver 8000

# Frontend (separate terminal)
cd frontend
python3 -m http.server 3000
```

## API Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register/` | Register |
| POST | `/api/auth/login/` | Login → token |
| GET  | `/api/auth/me/` | Current user profile |
| GET  | `/api/posts/` | All posts (or `?feed=following`) |
| POST | `/api/posts/` | Create post |
| POST | `/api/posts/{id}/like/` | Toggle like |
| GET  | `/api/profiles/` | List profiles (or `?search=…`) |
| POST | `/api/profiles/{id}/follow/` | Toggle follow |
| PATCH| `/api/profiles/update_profile/` | Update bio/avatar |
| GET/POST | `/api/posts/{id}/comments/` | List/add comments |
