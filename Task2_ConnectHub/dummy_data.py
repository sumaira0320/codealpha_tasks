import os
import django
import urllib.request
import ssl

# Bypass SSL issues if any
ssl._create_default_https_context = ssl._create_unverified_context

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'connecthub.settings')
django.setup()

from django.contrib.auth.models import User
from core.models import Post, Profile, Comment, Like

print("Creating awesome dummy data...")

# Create Users
users_data = ['ali_khan', 'sara_dev', 'tech_guru']
users = []
for un in users_data:
    user, created = User.objects.get_or_create(username=un)
    if created:
        user.set_password('password123')
        user.save()
        Profile.objects.get_or_create(user=user)
        # Update bio
        prof = user.profile
        prof.bio = f"Hello, I am {un}! Exploring the tech universe."
        prof.save()
    users.append(user)

# Download Media
os.makedirs('media/post_images', exist_ok=True)
os.makedirs('media/post_videos', exist_ok=True)

img_urls = [
    "https://images.unsplash.com/photo-1522202176988-66273c2fd55f?w=600&q=80",
    "https://images.unsplash.com/photo-1498050108023-c5249f4df085?w=600&q=80",
    "https://images.unsplash.com/photo-1555099962-4199c345e5dd?w=600&q=80"
]

print("Downloading images...")
for i, url in enumerate(img_urls):
    urllib.request.urlretrieve(url, f"media/post_images/dummy_{i}.jpg")
    
print("Downloading video...")
try:
    vid_url = "http://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerBlazes.mp4"
    urllib.request.urlretrieve(vid_url, "media/post_videos/dummy.mp4")
except Exception as e:
    print("Video download failed:", e)

print("Creating posts...")
# Post 1
p1 = Post.objects.create(user=users[0], content="Working on my new tech setup! Loving the CodeAlpha vibes 🚀 #CodeAlpha")
p1.image.name = 'post_images/dummy_0.jpg'
p1.save()

# Post 2
p2 = Post.objects.create(user=users[1], content="Web development is an absolute joy. Look at this neat code structure. 💻✨")
p2.image.name = 'post_images/dummy_1.jpg'
p2.save()

# Post 3 (Video)
p3 = Post.objects.create(user=users[2], content="Check out this cool animation video! Perfect for relaxing after a long coding session. 🎥🍿")
p3.video.name = 'post_videos/dummy.mp4'
p3.save()

# Post 4
p4 = Post.objects.create(user=users[0], content="Late night coding sessions require good coffee and a mechanical keyboard... ☕")
p4.image.name = 'post_images/dummy_2.jpg'
p4.save()

print("Adding likes and comments...")
# Add Likes and Comments
Like.objects.get_or_create(user=users[1], post=p1)
Like.objects.get_or_create(user=users[2], post=p1)
Comment.objects.get_or_create(user=users[1], post=p1, content="Looks awesome! 🔥")

Like.objects.get_or_create(user=users[0], post=p3)
Comment.objects.get_or_create(user=users[0], post=p3, content="Great video quality! Where did you find this?")

Like.objects.get_or_create(user=users[2], post=p2)
Comment.objects.get_or_create(user=users[2], post=p2, content="Clean code is the best code.")

print("Dummy data added successfully! Refresh your browser.")
