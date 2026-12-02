import requests, json, os, sys, time
from urllib.parse import urljoin
from bs4 import BeautifulSoup

URL = "https://egy.voxcinemas.com/movies/whatson"
TOKEN = os.environ["TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]
FILE = "seen.json"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}

html = None
for i in range(3):
    try:
        html = requests.get(URL, timeout=(10, 60), headers=HEADERS).text
        break
    except requests.exceptions.RequestException as e:
        print("محاولة", i + 1, "فشلت:", e)
        time.sleep(5)

if html is None:
    sys.exit("الموقع مردش")

soup = BeautifulSoup(html, "html.parser")

movies = {}
for a in soup.select('h3 a[href*="/movies/"]'):
    name = a.get_text(strip=True)
    if name:
        movies[urljoin(URL, a["href"])] = name

print("لقيت", len(movies), "فيلم")

if not movies:
    sys.exit("مفيش أفلام اتقرات")

seen = set(json.load(open(FILE))) if os.path.exists(FILE) else None

if seen is not None:
    for link in movies.keys() - seen:
        requests.get(
            f"https://api.telegram.org/bot{TOKEN}/sendMessage",
            params={
                "chat_id": CHAT_ID,
                "text": f"فيلم جديد نزل: {movies[link]}\n{link}",
            },
        )

json.dump(
    sorted((seen or set()) | set(movies)),
    open(FILE, "w"),
    ensure_ascii=False,
)
