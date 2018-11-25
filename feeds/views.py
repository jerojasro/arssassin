from django.contrib import messages
from django.http import Http404
from django.shortcuts import get_object_or_404
from django.shortcuts import redirect
from django.shortcuts import render
from django.shortcuts import reverse
from django.views.generic.list import ListView

from .models import FeedEntry
from .models import Feed
from . import services


def refresh_feed(request, feed_id):
    if request.method != 'POST':
        raise Http404()

    services.update_feed(get_object_or_404(Feed, id=feed_id))
    messages.add_message(request, messages.INFO, 'Updated')
    return redirect(reverse('feed-entries', args=[feed_id]))

class FeedView(ListView):
    model = FeedEntry
    paginate_by = 10
    template_name = 'feeds/feed_detail.html'

    def get_context_data(self, **kwargs):
        c = super().get_context_data(**kwargs)
        c["feed"] = get_object_or_404(Feed, id=self.kwargs['feed_id'])
        return c

    def get_queryset(self):
        feed = get_object_or_404(Feed, id=self.kwargs['feed_id'])
        return feed.entries.order_by('read', 'published_at')
