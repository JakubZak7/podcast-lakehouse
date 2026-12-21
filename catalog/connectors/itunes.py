import requests

from .base import BaseConnector, PodcastRecord

class ITunesConnector(BaseConnector):
    def fetch(self):
        responses = []
        for term in self.config.get("terms", []):
            params = {
                "term": term,
                "country": self.config.get("country", "PL"),
                "media": "podcast",
                "limit": self.config.get("limit", 200),
            }
            response = requests.get(self.source.base_url, params=params, timeout=30)
            response.raise_for_status()
            responses.append(response.json())
        return responses
    
    def parse(self, raw):
        records = []
        for item in raw.get("results", []):
            records.append(
                PodcastRecord(
                    external_id=str(item["collectionId"]),
                    title=item.get("collectionName", ""),
                    author=item.get("artistName", ""),
                    feed_url=item.get("feedUrl", ""),
                    website_url=item.get("collectionViewUrl", ""),
                    image_url=item.get("artworkUrl600", ""),
                    categories=[g for g in item.get("genres", []) if g != "Podcasts"],
                )
            )
        return records