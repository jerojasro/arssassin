from django.db import models

class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True)


class Feed(models.Model):
    name = models.CharField(max_length=500, unique=True)
    url = models.CharField(max_length=5000, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    tags = models.ManyToManyField(Tag, related_name='feeds')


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
    published_at = models.DateTimeField()
    title = models.CharField(max_length=500)
    body = models.TextField()
    read = models.BooleanField(default=False)

    tags = models.ManyToManyField(Tag, related_name='entries')

    class Meta:
        indexes = [
            models.Index(fields=['read', 'created_at'])
        ]
