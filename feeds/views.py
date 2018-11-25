from django.shortcuts import render
from django.views.generic.list import ListView
from django.shortcuts import get_object_or_404

from .models import Feed

class FeedView(ListView):
    model = Feed
    paginate_by = 10
    template_name = 'feeds/feed_detail.html'

    def get_queryset(self):
        feed = get_object_or_404(Feed, id=self.kwargs['feed_id'])
        return feed.entries.order_by('read', 'published_at')
