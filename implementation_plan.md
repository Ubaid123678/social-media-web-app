# Social Media Platform — Full-Stack Implementation Plan

A full-featured mini social media app with a Django REST API backend and a rich, modern HTML/CSS/JS frontend (single-page app style).

---

## Architecture Overview

```
social media web app/
├── backend/          ← Django + Django REST Framework
│   ├── manage.py
│   ├── requirements.txt
│   ├── core/         ← Django project settings
│   └── api/          ← Main app (users, posts, comments, likes, follows)
└── frontend/         ← Pure HTML + CSS + JS (no framework)
    ├── index.html    ← Entry point / Login+Register
    ├── feed.html     ← Home feed
    ← profile.html    ← User profiles
    ├── app.js        ← Central JS (API calls, routing)
    ├── auth.js       ← Login / Register logic
    ├── feed.js       ← Feed rendering
    ├── profile.js    ← Profile page logic
    └── style.css     ← Full design system
```

**Tech Stack:**
| Layer | Choice | Reason |
|---|---|---|
| Backend | Django 4.x + DRF | Robust ORM, auth, REST out-of-the-box |
| Database | SQLite (dev) | Zero config, easily swappable to Postgres |
| Frontend | HTML + Vanilla CSS + JS | As requested; SPA-style with fetch API |
| Auth | DRF Token Auth | Simple, stateless tokens stored in localStorage |

---

## Proposed Changes

### Backend — Django REST API

#### [NEW] `backend/requirements.txt`
- `django`, `djangorestframework`, `django-cors-headers`, `Pillow` (avatar uploads)

#### [NEW] `backend/core/` — Django project
- `settings.py` — CORS, DRF config, SQLite DB, media files
- `urls.py` — Root URL routing

#### [NEW] `backend/api/` — Main app
- **Models:**
  - `UserProfile` — extends Django `User` with avatar (optional image upload, defaults to initials), bio, followers M2M
  - `Post` — author FK, content (text), image (optional), timestamp, likes M2M
  - `Comment` — post FK, author FK, content, timestamp
- **Serializers** — DRF serializers for all models (nested where needed)
- **Views / ViewSets:**
  - `AuthView` — register, login, logout (token-based)
  - `UserProfileViewSet` — retrieve, update, follow/unfollow actions
  - `PostViewSet` — CRUD, like/unlike action, feed (following + own posts)
  - `CommentViewSet` — CRUD per post
- **URLs** — DRF Router + custom endpoints

---

### Frontend — HTML + CSS + JS

#### [NEW] `frontend/index.html` — Auth page (Login + Register)
#### [NEW] `frontend/feed.html` — Main feed
#### [NEW] `frontend/profile.html` — User profile
#### [NEW] `frontend/style.css` — Full design system

**Design Language:**
- Dark-mode first with electric indigo/violet accent palette
- Glassmorphism cards, frosted-glass navbar
- Smooth transitions and micro-animations (hover effects, like button pulse, skeleton loaders)
- Google Font: *Inter*

#### [NEW] `frontend/js/api.js` — Central API client (fetch wrapper with token auth)
#### [NEW] `frontend/js/auth.js` — Login/Register forms + token management
#### [NEW] `frontend/js/feed.js` — Fetch & render posts, create post, infinite-scroll feel
#### [NEW] `frontend/js/profile.js` — Profile page: user info, posts, follow/unfollow
#### [NEW] `frontend/js/components.js` — Reusable render functions (post card, comment, user card)

---

## Key Features

| Feature | Implementation |
|---|---|
| User Registration/Login | DRF Token Auth, JWT-like flow |
| User Profiles | Avatar upload, bio, follower/following counts |
| Create Posts | Text + optional image, shown in feed |
| Like Posts | Toggle like, animated heart button, live count |
| Follow/Unfollow | Toggle follow on profiles, updates feed |
| Comments | Expandable comment sections per post |
| Feed | Chronological posts from followed users + own |
| Search | Search users by username |

---

## Verification Plan

### Automated
- Run `python manage.py test` for backend model/view tests
- Seed database with fixture data for quick demo

### Manual Browser Testing
- Register two accounts, follow each other, post, like, comment
- Verify feed only shows followed users' posts
- Verify profile pages update follower counts live

---

## Open Questions

> [!IMPORTANT]
> **Avatar images**: Should users be able to upload profile pictures, or use auto-generated avatars (initials-based)? I'll default to **initials-based avatars** (colored by username hash) to keep setup simple — no file storage configuration needed.

> [!NOTE]
> **Running the app**: The backend will run on `http://localhost:8000` and the frontend will be served separately (via Python's `http.server` or just opening the HTML files). I'll include a startup script to launch both.
