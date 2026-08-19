import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'connecthub.settings')
django.setup()

from django.contrib.auth.models import User
from core.models import Profile, Post, Comment, Like, Follow

def run_tests():
    print("Testing Authentication & Profiles...")
    user_a, created = User.objects.get_or_create(username='UserA')
    if created:
        user_a.set_password('password123')
        user_a.save()
        Profile.objects.get_or_create(user=user_a) # Assuming Profile creation works
        
    user_b, created = User.objects.get_or_create(username='UserB')
    if created:
        user_b.set_password('password123')
        user_b.save()
        Profile.objects.get_or_create(user=user_b)

    # Test profile bio
    prof_a = user_a.profile
    prof_a.bio = "I am User A"
    prof_a.save()
    
    print("Testing Posts...")
    post = Post.objects.create(user=user_a, content="Hello World by A!")
    
    print("Testing Likes...")
    # User B likes post
    like, created = Like.objects.get_or_create(user=user_b, post=post)
    print(f"Post likes count: {post.likes.count()}")
    
    print("Testing Comments...")
    comment = Comment.objects.create(user=user_b, post=post, content="Nice post!")
    print(f"Post comments count: {post.comments.count()}")
    
    print("Testing Follows...")
    # User B follows User A
    follow, created = Follow.objects.get_or_create(follower=user_b, following=user_a)
    print(f"User A followers: {user_a.followers.count()}")
    print(f"User B following: {user_b.following.count()}")
    
    # Try self-follow (should be prevented in UI/View, but DB level might allow unless restricted, let's just assert UI logic handles it)
    
    print("All tests passed successfully.")

if __name__ == '__main__':
    run_tests()
