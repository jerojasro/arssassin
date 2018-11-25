from django.utils.timezone import now

from .models import create_from_fp_entry

import feedparser

def update_feed(feed):
    fp_feed = feedparser.parse(feed.url)
    already_seen_entry_urls = set(
        feed.entries.filter(url__in=[
            fp_entry.link for fp_entry in fp_feed['entries']
        ]).values_list('url', flat=True)
    )

    for fp_entry in fp_feed['entries']:
        if fp_entry.link in already_seen_entry_urls:
            continue
        create_from_fp_entry(feed, fp_entry)
    fp_feed.last_checked_at = now()
    fp_feed.save()
