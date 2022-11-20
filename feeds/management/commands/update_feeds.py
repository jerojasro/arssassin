import logging
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import wait

from django.core.management.base import BaseCommand

from feeds.models import Feed
from feeds.services import update_feed

logger = logging.getLogger(__name__)


def _update_feed(feed_id: int):
    feed = Feed.objects.get(id=feed_id)
    logger.info(f"updating {feed.name}: {feed.url}")
    try:
        update_feed(feed)
    except Exception as e:
        logging.error(f"Could not update {feed.name}")
        logging.error(e)
    logger.info(f"finished updating {feed.name}")


class Command(BaseCommand):
    def handle(self, *args, **kwargs):
        with ThreadPoolExecutor(max_workers=20) as executor:
            feedupdate_futures = [
                executor.submit(_update_feed, feed_id)
                for feed_id in Feed.objects.values_list("id", flat=True)
            ]

            wait(feedupdate_futures)
