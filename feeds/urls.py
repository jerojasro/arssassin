from django.urls import path

from .views import FeedView

urlpatterns = [
    path('<int:feed_id>/', FeedView.as_view(), name='feed-entries'),
]
