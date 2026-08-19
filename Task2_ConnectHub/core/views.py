from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from .models import Post, Profile, Comment, Like, Follow, Notification
from .forms import UserRegisterForm, ProfileForm, PostForm, CommentForm
from django.http import JsonResponse
import re

def process_mentions(text, sender, post):
    mentions = re.findall(r'@(\w+)', text)
    for username in mentions:
        try:
            mentioned_user = User.objects.get(username=username)
            if mentioned_user != sender:
                Notification.objects.create(
                    user=mentioned_user,
                    sender=sender,
                    post=post,
                    notification_type='mention',
                    text_preview=f"mentioned you in a post"
                )
        except User.DoesNotExist:
            pass

def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            Profile.objects.create(user=user)
            login(request, user)
            return redirect('home')
    else:
        form = UserRegisterForm()
    return render(request, 'core/register.html', {'form': form})

@login_required
def home(request):
    posts = Post.objects.filter(community__isnull=True).order_by('-created_at')
    # Attach is_liked to each post
    liked_post_ids = set(Like.objects.filter(user=request.user).values_list('post_id', flat=True))
    for post in posts:
        post.is_liked = post.id in liked_post_ids

    from django.utils import timezone
    from datetime import timedelta
    from .models import Story
    
    # Active stories (last 24 hours)
    recent_time = timezone.now() - timedelta(hours=24)
    stories = Story.objects.filter(created_at__gte=recent_time).select_related('user')
    
    return render(request, 'core/home.html', {'posts': posts, 'stories': stories})

@login_required
def profile(request, username):
    user_prof = get_object_or_404(User, username=username)
    posts = user_prof.posts.all()
    liked_post_ids = set(Like.objects.filter(user=request.user).values_list('post_id', flat=True))
    for post in posts:
        post.is_liked = post.id in liked_post_ids

    is_following = Follow.objects.filter(follower=request.user, following=user_prof).exists()
    
    saved_posts = user_prof.saved_posts.all()
    
    followers_count = user_prof.followers.count()
    following_count = user_prof.following.count()

    return render(request, 'core/profile.html', {
        'user_prof': user_prof,
        'posts': posts,
        'saved_posts': saved_posts,
        'is_following': is_following,
        'followers_count': followers_count,
        'following_count': following_count
    })

@login_required
def edit_profile(request):
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=request.user.profile)
        if form.is_valid():
            form.save()
            return redirect('profile', username=request.user.username)
    else:
        form = ProfileForm(instance=request.user.profile)
    return render(request, 'core/edit_profile.html', {'form': form})

@login_required
def post_detail(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    # Get top level comments
    comments = post.comments.filter(parent__isnull=True).order_by('-created_at')
    is_liked = post.likes.filter(user=request.user).exists()
    
    if request.method == 'POST':
        comment_form = CommentForm(request.POST)
        if comment_form.is_valid():
            new_comment = comment_form.save(commit=False)
            new_comment.post = post
            new_comment.user = request.user
            
            parent_id = request.POST.get('parent_id')
            if parent_id:
                new_comment.parent = get_object_or_404(Comment, id=parent_id)
                
            new_comment.save()
            
            process_mentions(new_comment.content, request.user, post)
            
            if post.user != request.user:
                Notification.objects.create(
                    user=post.user,
                    sender=request.user,
                    post=post,
                    notification_type='comment',
                    text_preview=new_comment.content[:50]
                )
            return redirect('post_detail', post_id=post.id)
    else:
        comment_form = CommentForm()
        
    return render(request, 'core/post_detail.html', {
        'post': post,
        'comments': comments,
        'comment_form': comment_form,
        'is_liked': is_liked,
        'likes_count': post.likes.count()
    })

from django.http import JsonResponse

@login_required
def toggle_like(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    like = Like.objects.filter(user=request.user, post=post).first()
    if like:
        like.delete()
        is_liked = False
        Notification.objects.filter(user=post.user, sender=request.user, post=post, notification_type='like').delete()
    else:
        Like.objects.create(user=request.user, post=post)
        is_liked = True
        if request.user != post.user:
            Notification.objects.create(
                user=post.user, sender=request.user, post=post, notification_type='like'
            )
        
    if request.headers.get('Accept') == 'application/json':
        return JsonResponse({'is_liked': is_liked, 'likes_count': post.likes.count()})
        
    return redirect(request.META.get('HTTP_REFERER', 'home'))

@login_required
def search_users(request):
    query = request.GET.get('q', '')
    users = User.objects.filter(username__icontains=query).exclude(id=request.user.id) if query else []
    return render(request, 'core/search.html', {'users': users, 'query': query})

@login_required
def toggle_follow(request, username):
    user_to_follow = get_object_or_404(User, username=username)
    if user_to_follow != request.user:
        follow = Follow.objects.filter(follower=request.user, following=user_to_follow).first()
        if follow:
            follow.delete()
            Notification.objects.filter(user=user_to_follow, sender=request.user, notification_type='follow').delete()
        else:
            Follow.objects.create(follower=request.user, following=user_to_follow)
            Notification.objects.create(
                user=user_to_follow, sender=request.user, notification_type='follow'
            )
    return redirect('profile', username=username)

@login_required
def notifications_view(request):
    notifs = request.user.notifications.all()
    notifs_to_show = list(notifs)
    notifs.update(is_read=True)
    return render(request, 'core/notifications.html', {'notifications': notifs_to_show})

@login_required
def settings_view(request):
    return render(request, 'core/settings.html')

@login_required
def create_post(request):
    if request.method == 'POST':
        content = request.POST.get('content')
        media = request.FILES.get('media')
        community_id = request.POST.get('community')
        
        post = Post(user=request.user, content=content)
        
        if community_id:
            from .models import Community
            try:
                post.community = Community.objects.get(id=community_id)
            except Community.DoesNotExist:
                pass
                
        if media:
            if media.content_type.startswith('video'):
                post.video = media
            else:
                post.image = media
        post.save()
        process_mentions(content, request.user, post)
    return redirect(request.META.get('HTTP_REFERER', 'home'))

@login_required
def toggle_save(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    if request.user in post.saved_by.all():
        post.saved_by.remove(request.user)
        is_saved = False
    else:
        post.saved_by.add(request.user)
        is_saved = True
        
    if request.headers.get('Accept') == 'application/json':
        return JsonResponse({'is_saved': is_saved})
    return redirect(request.META.get('HTTP_REFERER', 'home'))

@login_required
def delete_post(request, post_id):
    post = get_object_or_404(Post, id=post_id, user=request.user)
    if request.method == 'POST':
        post.delete()
    return redirect('home')

@login_required
def hashtag_feed(request, hashtag):
    posts = Post.objects.filter(content__icontains=f"#{hashtag}")
    liked_post_ids = set(Like.objects.filter(user=request.user).values_list('post_id', flat=True))
    for post in posts:
        post.is_liked = post.id in liked_post_ids
    return render(request, 'core/hashtag.html', {'posts': posts, 'hashtag': hashtag})

from django.db.models import Count, Q

@login_required
def explore(request):
    posts = Post.objects.filter(community__isnull=True).exclude(user=request.user).annotate(like_count=Count('likes')).order_by('-like_count')[:20]
    return render(request, 'core/explore.html', {'posts': posts})

@login_required
def inbox(request):
    users_chatted = User.objects.filter(
        Q(sent_messages__receiver=request.user) | Q(received_messages__sender=request.user)
    ).distinct().exclude(id=request.user.id)
    return render(request, 'core/inbox.html', {'users': users_chatted})

@login_required
def chat_view(request, username):
    other_user = get_object_or_404(User, username=username)
    from .models import Message
    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        if content:
            Message.objects.create(sender=request.user, receiver=other_user, content=content)
            return redirect('chat_view', username=username)
            
    messages = Message.objects.filter(
        Q(sender=request.user, receiver=other_user) | Q(sender=other_user, receiver=request.user)
    ).order_by('created_at')
    
    messages.filter(receiver=request.user, is_read=False).update(is_read=True)
    return render(request, 'core/chat.html', {'other_user': other_user, 'messages': messages})

@login_required
def add_story(request):
    if request.method == 'POST':
        media = request.FILES.get('media')
        if media:
            from .models import Story
            story = Story(user=request.user)
            if media.content_type.startswith('video'):
                story.video = media
            else:
                story.image = media
            story.save()
    return redirect('home')

@login_required
def edit_post(request, post_id):
    post = get_object_or_404(Post, id=post_id, user=request.user)
    if request.method == 'POST':
        content = request.POST.get('content', '')
        if content is not None:
            post.content = content
            post.save()
            return redirect('post_detail', post_id=post.id)
    return render(request, 'core/edit_post.html', {'post': post})

from .models import Product, Community
from .forms import ProductForm, CommunityForm

@login_required
def marketplace(request):
    products = Product.objects.all().order_by('-created_at')
    return render(request, 'core/marketplace.html', {'products': products})

@login_required
def add_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.seller = request.user
            product.save()
            return redirect('marketplace')
    else:
        form = ProductForm()
    return render(request, 'core/add_product.html', {'form': form})

@login_required
def communities(request):
    comms = Community.objects.all().order_by('-created_at')
    return render(request, 'core/communities.html', {'communities': comms})

@login_required
def create_community(request):
    if request.method == 'POST':
        form = CommunityForm(request.POST, request.FILES)
        if form.is_valid():
            comm = form.save(commit=False)
            comm.creator = request.user
            comm.save()
            comm.members.add(request.user)
            return redirect('communities')
    else:
        form = CommunityForm()
    return render(request, 'core/create_community.html', {'form': form})

@login_required
def community_detail(request, comm_id):
    comm = get_object_or_404(Community, id=comm_id)
    posts = comm.posts.all().order_by('-created_at')
    
    liked_post_ids = set(Like.objects.filter(user=request.user).values_list('post_id', flat=True))
    for post in posts:
        post.is_liked = post.id in liked_post_ids
        
    if request.method == 'POST' and 'join' in request.POST:
        if request.user in comm.members.all():
            comm.members.remove(request.user)
        else:
            comm.members.add(request.user)
        return redirect('community_detail', comm_id=comm.id)
        
    return render(request, 'core/community_detail.html', {'community': comm, 'posts': posts})
