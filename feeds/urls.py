from django.urls import path

from .views import FeedView
from .views import FeedsView
from .views import mark_all_as_read
from .views import mark_entry_as_read
from .views import mark_entry_as_unread
from .views import refresh_feed

urlpatterns = [
    path('entries/<int:entry_id>/mark_as_read', mark_entry_as_read, name='mark-entry-as-read'),
    path('entries/<int:entry_id>/mark_as_unread', mark_entry_as_unread, name='mark-entry-as-unread'),
    path('', FeedsView.as_view(), name='feeds'),
    path('<int:feed_id>/', FeedView.as_view(), name='feed-entries'),
    path('<int:feed_id>/refresh', refresh_feed, name='refresh-feed'),
    path('<int:feed_id>/mark_read', mark_all_as_read, name='mark-feed-as-read'),
]
