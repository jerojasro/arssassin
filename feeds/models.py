from datetime import datetime
from time import mktime
import pytz

from django.db import models
from django.utils.timezone import now

from app.model_fields import TruncatingCharField


class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True)


class Feed(models.Model):
    name = models.CharField(max_length=500, unique=True)
    title = TruncatingCharField(
        max_length=500,
        help_text='Title of the feed according to the feed author',
    )
    url = models.CharField(max_length=5000, unique=True)
    entries_unread = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    last_checked_at = models.DateTimeField(null=True)
    last_entry_at = models.DateTimeField(null=True, db_index=True)

    tags = models.ManyToManyField(Tag, related_name='feeds')

    def mark_as_read(self):
        self.entries_unread = 0
        self.save()
        self.entries.filter(read=False).update(read=True)

    def __str__(self):
        return f'{self.name} - {self.title}'

    class Meta:
        ordering = ['name']


class FeedCheckResult(models.Model):
    feed = models.ForeignKey(
        Feed,
        null=True,
        on_delete=models.SET_NULL,
        related_name='check_results',
    )
    url = models.CharField(max_length=5000)
    succesful = models.BooleanField()
    created_at = models.DateTimeField(auto_now_add=True)
    details = models.TextField(blank=True, default='')


class FeedEntry(models.Model):
    feed = models.ForeignKey(
        Feed,
        null=True,
        on_delete=models.SET_NULL,
        related_name='entries',
    )
    url = models.CharField(max_length=5000)
    created_at = models.DateTimeField(auto_now_add=True)
    published_at = models.DateTimeField(db_index=True)
    title = models.CharField(max_length=500)
    body = models.TextField()
    read = models.BooleanField(default=False)

    tags = models.ManyToManyField(Tag, related_name='entries')

    class Meta:
        indexes = [
            models.Index(fields=['read', 'published_at']),
            models.Index(fields=['feed', 'read'])
        ]

    def set_read_as(self, val):
        if self.read == val:
            return

        if val:
            self.feed.entries_unread -= 1
        else:
            self.feed.entries_unread += 1
        self.read = val
        self.save()
        self.feed.save()


def as_dt(structtime):
    dt = datetime.fromtimestamp(mktime(structtime))
    return pytz.utc.localize(dt)


def entry_pub_date(fpe):
    entry_ts = now()
    if 'updated_parsed' in fpe:
        entry_ts = as_dt(fpe.updated_parsed)
    if 'published_parsed' in fpe:
        entry_ts = as_dt(fpe.published_parsed)

    return entry_ts


def entry_body(fpe):
    body = ''
    if 'content' in fpe:
        for content_version in fpe.content:
            if content_version.type == 'text/html':
                body = content_version.value
    elif 'summary_detail' in fpe:
        body = fpe.summary_detail.value

    if body:
        return body

    return '<a href="{}">See on site</a>'.format(fpe.link)


def create_from_fp_entry(feed: Feed, fpe):
    fe = FeedEntry(
        feed=feed,
        url=fpe.link,
        title=fpe.title,
        published_at=entry_pub_date(fpe),
        body=entry_body(fpe),
    )

    fe.full_clean()
    fe.save()

    return fe
