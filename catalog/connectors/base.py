from dataclasses import dataclass, field

@dataclass
class PodcastRecord:
    external_id: str
    title: str
    author: str = ""
    description: str = ""
    feed_url: str = ""
    website_url: str = ""
    image_url: str = ""
    language: str = ""
    categories: list[str] = field(default_factory=list)


class BaseConnector:
    def __init__(self, source):
        self.source = source
        self.config = source.config
    
    def fetch(self):
        "Pobiera surowe dane ze źródła i zwraca listę surowych odpowiedzi"
        raise NotImplementedError
    
    def parse(self, raw):
        "Zamienia surową odpowiedź na listę rekordów PodcastRecord"
        raise NotImplementedError
    