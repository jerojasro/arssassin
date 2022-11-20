from django.utils.timezone import now

from .models import create_from_fp_entry
from .models import Feed

import feedparser


def update_feed(feed: Feed):
    fp_feed = feedparser.parse(feed.url)

    _add_only_new(feed, fp_feed)

    last_entry = feed.entries.all().order_by("-published_at").first()
    unread_entries = feed.entries.filter(read=False).count()

    feed.title = fp_feed.feed.title
    feed.last_checked_at = now()
    if last_entry:
        feed.last_entry_at = last_entry.published_at
    feed.entries_unread = unread_entries
    feed.save()


def _add_only_new(feed: Feed, fp_feed):
    for entry in fp_feed.entries:
        if "link" not in entry:
            entry["link"] = feed.url

    already_seen_entry_urls = set(
        feed.entries.filter(
            url__in=[fp_entry.link for fp_entry in fp_feed["entries"]]
        ).values_list("url", flat=True)
    )

    for fp_entry in fp_feed["entries"]:
        if fp_entry.link in already_seen_entry_urls:
            continue
        create_from_fp_entry(feed, fp_entry)
