import json
import time
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "images"
API = "https://commons.wikimedia.org/w/api.php"


REPLACEMENTS = {
    "ballon": "File:Wilson soccer ball officialC.jpg",
    "chien": "File:Dülmen, Hausdülmen, Golden Retriever -- 2022 -- 5530.jpg",
    "mouche": "File:Macro portrait of a housefly Musca domestica.jpg",
    "verre": "File:Water pouring from a faucet into a clear glass cup. (15054813052).jpg",
}


def fetch_image_info(title: str) -> dict:
    params = {
        "action": "query",
        "format": "json",
        "titles": title,
        "prop": "imageinfo",
        "iiprop": "url|mime|extmetadata",
        "iiurlwidth": 640,
    }
    request = Request(f"{API}?{urlencode(params)}", headers={"User-Agent": "MiniProjetChose/1.0"})
    with urlopen(request, timeout=30) as response:
        data = json.loads(response.read().decode("utf-8"))
    page = next(iter(data["query"]["pages"].values()))
    return {"title": page["title"], **page["imageinfo"][0]}


def download(url: str, path: Path) -> None:
    request = Request(url, headers={"User-Agent": "MiniProjetChose/1.0"})
    for attempt in range(5):
        try:
            with urlopen(request, timeout=60) as response:
                path.write_bytes(response.read())
            return
        except HTTPError as error:
            if error.code != 429 or attempt == 4:
                raise
            time.sleep(6 + attempt * 5)


def main() -> None:
    for conclusion, title in REPLACEMENTS.items():
        info = fetch_image_info(title)
        ext = ".png" if info.get("mime") == "image/png" else ".jpg"
        output = OUT / f"{conclusion}{ext}"
        download(info["thumburl"] or info["url"], output)
        print(f"{conclusion}: {output.name} <- {info['title']}")
        time.sleep(2)


if __name__ == "__main__":
    main()
