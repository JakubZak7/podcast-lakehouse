import feedparser
import requests
from django.core.management.base import BaseCommand

from catalog.models import Podcast
from catalog.connectors.rss import parse_feed

class Command(BaseCommand):
    help = "Pokazuje, co jest w feedzie jednego podcastu (Ale bez zapisu)"

    def handle(self, *args, **options):
        podcast = Podcast.objects.exclude(feed_url="").filter(title__icontains="historia").first()
        print(podcast.title, podcast.feed_url)

        
        response = requests.get(podcast.feed_url, timeout=30)
        print(response.status_code, len(response.content) // 1024, "KB")

        feed = feedparser.parse(response.content)
        print("odcinków:", len(feed.entries))

        entry = feed.entries[0]
        print("klucze:", list(entry.keys()))
        for key in ["id", "title", "published", "itunes_duration", "enclosures"]:
            print(key, "=", entry.get(key))

        records = parse_feed(response.content)
        print("rekordów: ", len(records))
        print(records[0])
