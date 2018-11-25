from django.urls import path

from .views import FeedView
from .views import refresh_feed

urlpatterns = [
    path('<int:feed_id>/', FeedView.as_view(), name='feed-entries'),
    path('<int:feed_id>/refresh', refresh_feed, name='refresh-feed'),
]
