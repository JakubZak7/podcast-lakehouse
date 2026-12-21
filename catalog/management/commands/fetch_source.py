import time
from dataclasses import asdict

from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from catalog.connectors import CONNECTORS
from catalog.models import FetchRun, Podcast, Source

class Command(BaseCommand):
    help = "Pobiera dane z jednego źródła (wersja synchroniczna)"

    def add_arguments(self, parser):
        parser.add_argument("slug")

    def handle(self, *args, slug, **options):
        try:
            source = Source.objects.get(slug=slug)
        except Source.DoesNotExist:
            raise CommandError(f"Źródło o slug '{slug}' nie istnieje.")
        
        connector_class = CONNECTORS.get(slug)
        if connector_class is None:
            raise CommandError(f"Nie znaleziono konektora dla źródła '{slug}'.")
        
        run = FetchRun.objects.create(source=source)
        start = time.perf_counter()
        try:
            connector = connector_class(source)
            for raw in connector.fetch():
                for record in connector.parse(raw):
                    data = asdict(record)
                    external_id = data.pop("external_id")
                    _, created = Podcast.objects.update_or_create(
                        source= source,
                        external_id=external_id,
                        defaults=data,
                    )
                    run.items_seen += 1
                    run.items_new += int(created)
                run.status = FetchRun.Status.SUCCESS
        except Exception as exc:
            run.status = FetchRun.Status.FAILED
            run.error = repr(exc)
            raise
        finally:
            run.finished_at = timezone.now()
            run.save()
            elapsed = time.perf_counter() - start
            self.stdout.write(
                f"{run.status}: widziane={run.items_seen}, nowe={run.items_new}, czas={elapsed:.1f}s"
            )