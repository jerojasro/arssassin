import logging

from django.core.management.base import BaseCommand, CommandError

from feeds.models import Feed
from feeds.services import update_feed

logger = logging.getLogger(__name__)

def _update_feed(feed):
    try:
        update_feed(feed)
    except Exception as e:
        logging.error(f"Could not update {feed.name}")
        logging.error(e)

class Command(BaseCommand):
    def handle(self, *args, **kwargs):
        for feed in Feed.objects.all():
            _update_feed(feed)
