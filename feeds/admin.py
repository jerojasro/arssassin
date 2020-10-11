from django.contrib import admin
from .models import Feed


class FeedAdmin(admin.ModelAdmin):
    fields = ['name', 'title', 'url']

admin.site.register(Feed, FeedAdmin)
