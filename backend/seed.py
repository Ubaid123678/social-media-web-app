#!/usr/bin/env python3
"""
Seed script — creates demo users, posts, comments, follows, and likes.
Run with: python3 seed.py
"""
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from django.contrib.auth.models import User
from rest_framework.authtoken.models import Token
from social.models import UserProfile, Post, Comment

USERS = [
    {"username": "alice",   "password": "pass1234", "first_name": "Alice",  "last_name": "Chen",    "bio": "Designer & coffee addict ☕"},
    {"username": "bob",     "password": "pass1234", "first_name": "Bob",    "last_name": "Smith",   "bio": "Software engineer. I build things."},
    {"username": "carol",   "password": "pass1234", "first_name": "Carol",  "last_name": "Davis",   "bio": "Traveler 🌍 | Photographer 📷"},
    {"username": "dave",    "password": "pass1234", "first_name": "Dave",   "last_name": "Wilson",  "bio": "Indie game dev & music lover 🎮🎵"},
    {"username": "eve",     "password": "pass1234", "first_name": "Eve",    "last_name": "Martinez","bio": "ML researcher. Python & PyTorch."},
]

POSTS = [
    ("alice",  "Just shipped a new design system for our product 🎨 Consistency is everything!"),
    ("alice",  "Morning routine: espresso, sketching wireframes, more espresso ☕"),
    ("bob",    "Refactored 2000 lines of legacy code today. It's beautiful now 😌"),
    ("bob",    "Hot take: readable code > clever code. Always. #devthoughts"),
    ("carol",  "Golden hour in Kyoto 🌅 Nothing beats this light."),
    ("carol",  "Packing for Iceland next week. Any tips? 🧊❄️"),
    ("dave",   "Day 47 of building my indie game. The procedural dungeon generator finally works!"),
    ("dave",   "Found this incredible jazz record at a thrift store. Lo-fi coding sessions are set 🎷"),
    ("eve",    "Our new model beats GPT-4 on 3 benchmarks. Paper dropping next week 🔥"),
    ("eve",    "Nothing like debugging a CUDA kernel at 2am. Miss when bugs were just off-by-one errors."),
]

COMMENTS = [
    (0, "bob",   "This looks stunning! What tools did you use?"),
    (0, "carol", "Love the color palette 😍"),
    (2, "alice", "What was the biggest pain point in the refactor?"),
    (2, "eve",   "Would love to see a blog post on this!"),
    (4, "alice", "This photo is absolutely magical ✨"),
    (4, "dave",  "The colors are insane. What camera?"),
    (6, "bob",   "Procedural generation is so satisfying when it works!"),
    (8, "bob",   "Can't wait to read the paper! What dataset did you use?"),
    (8, "alice", "🔥🔥🔥 Congrats Eve!"),
    (9, "dave",  "CUDA debugging is a special kind of suffering 😂"),
]

# Follow pairs: (follower, followed)
FOLLOWS = [
    ("alice", "bob"), ("alice", "carol"), ("alice", "eve"),
    ("bob",   "alice"), ("bob",   "eve"),
    ("carol", "alice"), ("carol", "dave"),
    ("dave",  "bob"),   ("dave",  "carol"),
    ("eve",   "alice"), ("eve",   "bob"),
]

# Likes: (post_index, liker_username)
LIKES = [
    (0, "bob"), (0, "carol"), (0, "eve"),
    (1, "bob"), (1, "dave"),
    (2, "alice"), (2, "carol"),
    (4, "alice"), (4, "dave"), (4, "eve"),
    (6, "alice"), (6, "eve"),
    (8, "alice"), (8, "bob"), (8, "carol"), (8, "dave"),
]


def run():
    print("🌱 Seeding database...")

    # Create users
    user_objects = {}
    for u in USERS:
        user, created = User.objects.get_or_create(username=u["username"])
        if created:
            user.set_password(u["password"])
            user.first_name = u["first_name"]
            user.last_name  = u["last_name"]
            user.save()
            profile = UserProfile.objects.get_or_create(user=user)[0]
            profile.bio = u["bio"]
            profile.save()
            Token.objects.get_or_create(user=user)
            print(f"  ✅ Created user: {user.username}")
        else:
            print(f"  ⏭  Skipping existing user: {user.username}")
        user_objects[u["username"]] = user

    # Create posts
    post_objects = []
    if Post.objects.count() == 0:
        for username, content in POSTS:
            post = Post.objects.create(author=user_objects[username], content=content)
            post_objects.append(post)
            print(f"  📝 Post by {username}: {content[:40]}…")
    else:
        post_objects = list(Post.objects.all().order_by('created_at')[:len(POSTS)])
        print(f"  ⏭  Posts already exist, using existing {len(post_objects)} posts.")

    # Create comments
    if Comment.objects.count() == 0:
        for post_idx, username, content in COMMENTS:
            if post_idx < len(post_objects):
                Comment.objects.create(
                    post=post_objects[post_idx],
                    author=user_objects[username],
                    content=content
                )
        print(f"  💬 Created {len(COMMENTS)} comments.")

    # Create follows
    for follower_name, followed_name in FOLLOWS:
        follower_profile = user_objects[follower_name].profile
        followed_profile = user_objects[followed_name].profile
        if follower_profile not in followed_profile.followers.all():
            followed_profile.followers.add(follower_profile)
    print(f"  👥 Set up {len(FOLLOWS)} follow relationships.")

    # Create likes
    for post_idx, liker_name in LIKES:
        if post_idx < len(post_objects):
            post_objects[post_idx].likes.add(user_objects[liker_name])
    print(f"  ❤️  Set up {len(LIKES)} likes.")

    print("\n✅ Done! Demo accounts (password: pass1234):")
    for u in USERS:
        print(f"   👤 {u['username']}")


if __name__ == '__main__':
    run()
