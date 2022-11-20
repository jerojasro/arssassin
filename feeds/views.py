from django.contrib import messages
from django.http import Http404
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.shortcuts import redirect
from django.shortcuts import reverse
from django.views.generic.list import ListView

from .models import FeedEntry
from .models import Feed
from . import services

from logging import getLogger

logger = getLogger(__name__)


def refresh_feed(request, feed_id):
    if request.method != "POST":
        raise Http404()

    services.update_feed(get_object_or_404(Feed, id=feed_id))
    messages.add_message(request, messages.INFO, "Updated")
    return redirect(reverse("feed-entries", args=[feed_id]))


def _toggle_entry_read(request, entry_id, val):
    if request.method != "POST" or not request.is_ajax():
        raise Http404()

    entry = get_object_or_404(FeedEntry, id=entry_id)
    entry.set_read_as(val)

    return JsonResponse(
        {
            "entry_id": entry.id,
            "read": entry.read,
        }
    )


def mark_entry_as_unread(request, entry_id):
    return _toggle_entry_read(request, entry_id, False)


def mark_entry_as_read(request, entry_id):
    return _toggle_entry_read(request, entry_id, True)


def mark_all_as_read(request, feed_id):
    feed = get_object_or_404(Feed, id=feed_id)
    feed.mark_as_read()
    return redirect(reverse("feed-entries", args=[feed_id]))


class FeedView(ListView):
    model = FeedEntry
    paginate_by = 10
    template_name = "feeds/feed_detail.html"

    def dispatch(self, request, *args, **kwargs):
        self._feed = get_object_or_404(Feed, id=kwargs["feed_id"])
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        c = super().get_context_data(**kwargs)
        c["feed"] = self._feed
        return c

    def get_queryset(self):
        return self._feed.entries.order_by("read", "-published_at")


class FeedsView(ListView):
    model = Feed
    paginate_by = 100
    template_name = "feeds/feeds.html"

    def get_queryset(self):
        return Feed.objects.only(
            "name", "entries_unread", "title", "last_entry_at"
        ).order_by("-entries_unread")
