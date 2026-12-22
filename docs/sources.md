## Polskie Radio
- Adres: https://www.polskieradio.pl/podcasty/<seria>/<odcinek>
- Typ: HTML, ale generowany po stronie serwera (Next.js), więc przeglądarka
  w kodzie nie będzie potrzebna.
- robots.txt: nie ma (404).
- Regulamin: https://www.polskieradio.pl/13/11807/Artykul/3643432,Regulamin
  Nie pozwalają kopiować ani zapisywać materiałów bez pisemnej zgody.
- Skąd wziąć dane: w HTML siedzi JSON-LD i tam jest prawie wszystko: data,
  długość, opis, słowa kluczowe, język, link do audio i rozmiar.
- RSS: brak informacji na stronie
- Audio: zwykły link do MP3 (cdn6.polskieradio.pl). Serwer daje ETag
  i pozwala wznawiać pobieranie.
- Przykład: odcinek 21 min waży 52 MB, czyli ok. 320 kb/s.
- Ryzyko: regulamin i to, że mogą przebudować stronę.
- Decyzja: Metadane sie przydadzą


## Radio Kraków 
- Adres: https://radiokrakow.pl/podcasty
- Typ: zwykły statyczny HTML.
- robots.txt: jest, /podcasty można. Zablokowane m.in. /api/, /admin/
  i wyszukiwarka. Mają sitemap.xml.
- Regulamin: nie znalazłem, jest tylko polityka prywatności.
- Skąd wziąć dane: z HTML. Audio siedzi w znaczniku <audio>, data w JSON-LD.
- RSS: jest (https://radiokrakow.pl/rss.xml), ale to kanał z całej strony.
  Na 40 wpisów tylko 13 ma audio.
- Audio: zwykłe MP3, link bez domeny, więc trzeba ją dokleić.
- Ryzyko: zmiany na stronie, w RSS są tylko najnowsze rzeczy, a brak
  regulaminu nie znaczy, że nie będzie z tym problemów
- Decyzja: Chyba najprostsze ze wszytkich źródeł nie licząc api

## Radio 357 
- Adres: https://radio357.pl/podcasty/audycje/
- Typ: WordPress, ale listy dociąga JavaScript z osobnego API.
- robots.txt: pozwala na wszystko.
- Regulamin: Nie znalazłem
- Skąd wziąć dane: ukryte API, działa bez logowania:
  https://static.radio357.pl/api/content/v1/podcasts?page=1
  250 pozycji na stronę, razem 34 650. Bez "page" zwraca błąd 400.
- RSS: nie znalazłem.
- Audio: tylko po zalogowaniu (dla patronów).
- Ryzyko: API nie jest udokumentowane, mogą je zmienić w każdej chwili.
- Decyzja: Metadane się przydadza

## Radio Nowy Świat 
- Adres: https://nowyswiat.online/podcasty
- Typ: HTML, linki do audio są od razu w kodzie strony.
- robots.txt: pozwala na wszystko.
- Regulamin: jeszcze nie znalazłem, do sprawdzenia.
- Audio: publicznie widzę tylko zapowiedzi (katalog mp3previews).
  Całe odcinki pewnie po zalogowaniu, nie sprawdzałem.
- Decyzja: Nie przyda się

## iTunes Search API
- Darmowe, bez klucza. Używam do znajdowania podcastów i adresów RSS.
- Max 100 wyników na hasło, ok. 20 zapytań na minutę.
- Decyzja: biorę, już działa.


## RSS podcastów
- Z tego biorę odcinki i linki do audio.
- Działa ETag / Last-Modified, zdarzają się martwe kanały (404).
- Decyzja: biorę, już działa.


## Jeszcze nie sprawdzone
- Podcast Index API (trzeba założyć klucz).
- Spotify / Apple Podcasts.