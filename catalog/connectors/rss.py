from dataclasses import dataclass
from datetime import datetime, timezone

import feedparser

@dataclass
class EpisodeRecord:
    guid: str
    title: str
    audio_url: str
    description: str = ""
    published_at: datetime | None = None
    duration_seconds: int | None = None
    audio_size_bytes: int | None = None


def parse_duration(text):
    "'Zapisywało sie np. 00:44:00, '44:00', albo 2640 sekund, a chcemy jedną stała wartość"
    if not text:
        return None
    
    seconds = 0
    try:
        for part in text.split(":"):
            seconds = seconds * 60 + int(float(part))
    except ValueError:
        return None
    return seconds if seconds >= 0 else None

def parse_feed(content):
    "Zamienia zawartość pliku RSS (xml) na listę EpisodeRecord"
    records = []
    for entry in feedparser.parse(content).entries:
        enclosures = entry.get("enclosures", [])
        if not enclosures or not enclosures[0].get("href"):
            continue #Zakładam że jeśli nie ma audio to nie da się zrobić transkrypcji
        
        audio = enclosures[0]

        published = entry.get("published_parsed")
        length = audio.get("length","")

        records.append(
            EpisodeRecord(
                guid=(entry.get("id") or audio["href"])[:500],
                title=entry.get("title", "")[:500],
                audio_url=audio["href"],
                description=entry.get("summary",""),
                published_at=datetime(*published[:6], tzinfo=timezone.utc) if published else None,
                duration_seconds=parse_duration(entry.get("itunes_duration")),
                audio_size_bytes=int(length) if length.isdigit() and int(length) > 0 else None,
            )
        )
    return records