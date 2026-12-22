import time
from dataclasses import asdict
import requests 
from django.core.management.base import BaseCommand
from django.utils import timezone
from catalog.connectors.rss import parse_feed
from catalog.models import Episode, FetchRun, Source

from catalog.storage import save_raw

class Command(BaseCommand):
    help = "Pobiera odcinki z kanału RSS (ponownie wersja syncrhoniczna tak samo jak fetch source)"

    def add_arguments(self, parser):
        parser.add_argument("slug")
        parser.add_argument("--limit", type=int, default=5, help="ile feedów pobierać w jednym momencie")

    def handle(self, *args, slug, limit, **options):
        source = Source.objects.get(slug=slug)
        podcasts = source.podcasts.exclude(feed_url="").order_by("id")[:limit]

        run = FetchRun.objects.create(source=source)
        start = time.perf_counter()
        errors = []
        unchanged = 0

        for podcast in podcasts:
            try:
                headers = {}
                if podcast.feed_etag:
                    headers["If-None-Match"] = podcast.feed_etag
                if podcast.feed_last_modified:
                    headers["If-Modified-Since"] = podcast.feed_last_modified

                response = requests.get(podcast.feed_url, headers=headers, timeout=30)
                if response.status_code == 304:
                    unchanged += 1
                    continue
                response.raise_for_status()

                key = f"rss/{podcast.id}/{timezone.now():%Y%m%dT%H%M%S}.xml"
                save_raw(key, response.content)
                for record in parse_feed(response.content):
                    data = asdict(record)
                    guid = data.pop("guid")
                    _, created = Episode.objects.update_or_create(
                        podcast=podcast, guid=guid, defaults=data
                    )
                    run.items_seen += 1
                    run.items_new += int(created)

                podcast.feed_etag = response.headers.get("ETag", "")[:255]
                podcast.feed_last_modified = response.headers.get("Last-Modified", "")[:100]
                podcast.save(update_fields=["feed_etag", "feed_last_modified"])
            except Exception as exc:
                errors.append(f"{podcast.id} {podcast.feed_url}: {exc!r}")
                self.stderr.write(errors[-1])

        run.status = FetchRun.Status.SUCCESS
        run.error = "\n".join(errors)
        run.finished_at = timezone.now()
        run.save()
        self.stdout.write(
            f"feedy={len(podcasts)}, bez_zmian={unchanged}, błędy={len(errors)}, odcinki={run.items_seen}, "
            f"nowe={run.items_new}, czas={time.perf_counter() - start:.1f}s"
        )
