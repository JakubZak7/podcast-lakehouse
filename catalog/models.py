from django.db import models

class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Source(TimeStampedModel):
    class Kind(models.TextChoices):
        API = "api", "API"
        HTML = "html", "Statyczny HTML"
        SPA = "spa", "Dynamiczne SPA"

    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=50, unique=True)
    kind = models.CharField(max_length=10, choices=Kind.choices)
    base_url = models.URLField()
    is_active = models.BooleanField(default=True)
    fetch_interval_minutes = models.PositiveIntegerField(default=1440)
    config = models.JSONField(default=dict, blank=True)

    def __str__(self):
        return self.name


class Podcast(TimeStampedModel):
    source = models.ForeignKey(Source, on_delete=models.PROTECT, related_name="podcasts")
    external_id = models.CharField(max_length=255)
    title = models.CharField(max_length=500)
    author = models.CharField(max_length=255, blank=True)
    description = models.TextField(blank=True)
    feed_url = models.URLField(max_length=1000, blank=True)
    feed_etag = models.CharField(max_length=255, blank=True)
    feed_last_modified = models.CharField(max_length=100, blank=True)
    website_url = models.URLField(max_length=1000, blank=True)
    image_url = models.URLField(max_length=1000, blank=True)
    language = models.CharField(max_length=20, blank=True)
    categories = models.JSONField(default=list, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["source", "external_id"], name="uniq_podcast_per_source"),
        ]

    def __str__(self):
        return self.title
    
class Episode(TimeStampedModel):
    class Status(models.TextChoices):
        NEW = "new", "Nowy"
        DOWNLOADED = "downloaded", "Pobrany"
        TRANSCRIBED = "transcribed", "Przetranskrybowany"
        FAILED = "failed", "Błąd"

    podcast = models.ForeignKey(Podcast, on_delete=models.CASCADE, related_name="episodes")
    guid = models.CharField(max_length=500)
    title = models.CharField(max_length=500)
    description = models.TextField(blank=True)
    published_at = models.DateTimeField(null=True, blank=True)
    duration_seconds = models.PositiveIntegerField(null=True, blank=True)
    audio_url = models.URLField(max_length=2000)
    audio_size_bytes = models.PositiveBigIntegerField(null=True, blank=True)
    audio_object_key = models.CharField(max_length=500, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.NEW, db_index=True)

    class Meta:
        ordering = ["-published_at"]
        constraints = [
            models.UniqueConstraint(fields=["podcast", "guid"], name="uniq_episode_per_podcast"),
        ]
        indexes = [
            models.Index(fields=["published_at"]),
        ]

    def __str__(self):
        return self.title
    

class FetchRun(models.Model):
    class Status(models.TextChoices):
        RUNNING = "running", "W trakcie"
        SUCCESS = "success", "Sukces"
        FAILED = "failed", "Błąd"

    source = models.ForeignKey(Source, on_delete=models.CASCADE, related_name="runs")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.RUNNING)
    started_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    items_seen = models.PositiveIntegerField(default=0)
    items_new = models.PositiveIntegerField(default=0)
    error = models.TextField(blank=True)

    class Meta:
        ordering = ["-started_at"]

    def __str__(self):
        return f"{self.source} @ {self.started_at:%Y-%m-%d %H:%M}"

    @property
    def duration_seconds(self):
        if self.finished_at is None:
            return None
        return (self.finished_at - self.started_at).total_seconds()