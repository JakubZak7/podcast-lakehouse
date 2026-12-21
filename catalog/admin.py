from django.contrib import admin
from .models import Episode, FetchRun, Podcast, Source


@admin.register(Source)
class SourceAdmin(admin.ModelAdmin):
    list_display = ["name", "kind", "is_active", "fetch_interval_minutes"]
    list_filter = ["kind", "is_active"]
    prepopulated_fields = {"slug": ["name"]}


@admin.register(Podcast)
class PodcastAdmin(admin.ModelAdmin):
    list_display = ["title", "author", "source", "language"]
    list_filter = ["source", "language"]
    search_fields = ["title", "author"]


@admin.register(Episode)
class EpisodeAdmin(admin.ModelAdmin):
    list_display = ["title", "podcast", "published_at", "duration_seconds", "status"]
    list_filter = ["status", "podcast__source"]
    search_fields = ["title", "podcast__title"]
    autocomplete_fields = ["podcast"]
    date_hierarchy = "published_at"


@admin.register(FetchRun)
class FetchRunAdmin(admin.ModelAdmin):
    list_display = ["source", "status", "started_at", "finished_at", "items_seen", "items_new"]
    list_filter = ["source", "status"]