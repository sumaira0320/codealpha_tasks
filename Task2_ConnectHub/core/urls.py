from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='core/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('profile/<str:username>/', views.profile, name='profile'),
    path('profile/edit', views.edit_profile, name='edit_profile'),
    path('search/', views.search_users, name='search_users'),
    path('notifications/', views.notifications_view, name='notifications'),
    path('settings/', views.settings_view, name='settings'),
    path('post/create/', views.create_post, name='create_post'),
    path('post/<int:post_id>/save/', views.toggle_save, name='toggle_save'),
    path('post/<int:post_id>/delete/', views.delete_post, name='delete_post'),
    path('tag/<str:hashtag>/', views.hashtag_feed, name='hashtag_feed'),
    path('explore/', views.explore, name='explore'),
    path('inbox/', views.inbox, name='inbox'),
    path('chat/<str:username>/', views.chat_view, name='chat_view'),
    path('story/add/', views.add_story, name='add_story'),
    path('post/<int:post_id>/', views.post_detail, name='post_detail'),
    path('post/<int:post_id>/edit/', views.edit_post, name='edit_post'),
    path('marketplace/', views.marketplace, name='marketplace'),
    path('marketplace/add/', views.add_product, name='add_product'),
    path('communities/', views.communities, name='communities'),
    path('communities/create/', views.create_community, name='create_community'),
    path('community/<int:comm_id>/', views.community_detail, name='community_detail'),
    path('post/<int:post_id>/like/', views.toggle_like, name='toggle_like'),
    path('user/<str:username>/follow/', views.toggle_follow, name='toggle_follow'),
]
