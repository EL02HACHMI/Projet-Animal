import json
import time
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "images"
ATTRIBUTIONS = OUT / "ATTRIBUTIONS.md"
API = "https://commons.wikimedia.org/w/api.php"


SEARCHES = {
    "aigle": "eagle bird photo",
    "armoire": "wardrobe furniture photo",
    "ballon": "football ball photo",
    "chaise": "chair furniture photo",
    "chat": "domestic cat photo",
    "chien": "dog photo",
    "elephant": "elephant animal photo",
    "girafe": "giraffe animal photo",
    "mouche": "housefly insect photo",
    "mouette": "seagull bird photo",
    "moustique": "mosquito insect photo",
    "train": "passenger train photo",
    "trottinette": "kick scooter photo",
    "verre": "drinking glass photo",
    "voiture": "car automobile photo",
}


def fetch_json(params: dict) -> dict:
    url = f"{API}?{urlencode(params)}"
    request = Request(url, headers={"User-Agent": "MiniProjetChose/1.0"})
    with urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def search_image(query: str) -> dict:
    data = fetch_json(
        {
            "action": "query",
            "format": "json",
            "generator": "search",
            "gsrnamespace": 6,
            "gsrsearch": query,
            "gsrlimit": 20,
            "prop": "imageinfo",
            "iiprop": "url|mime|extmetadata",
            "iiurlwidth": 640,
        }
    )

    pages = data.get("query", {}).get("pages", {}).values()
    for page in pages:
        info = page.get("imageinfo", [{}])[0]
        mime = info.get("mime", "")
        url = info.get("thumburl") or info.get("url")
        if mime in {"image/jpeg", "image/png"} and url:
            return {"title": page["title"], **info}

    raise RuntimeError(f"No usable image found for {query!r}")


def download(url: str, path: Path) -> None:
    request = Request(url, headers={"User-Agent": "MiniProjetChose/1.0"})
    for attempt in range(4):
        try:
            with urlopen(request, timeout=60) as response:
                path.write_bytes(response.read())
            return
        except HTTPError as error:
            if error.code != 429 or attempt == 3:
                raise
            time.sleep(4 + attempt * 4)


def metadata_value(metadata: dict, key: str) -> str:
    value = metadata.get(key, {}).get("value", "")
    return " ".join(str(value).split())


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Attributions des images",
        "",
        "Images telechargees depuis Wikimedia Commons via l'API publique.",
        "",
        "| Conclusion | Fichier Commons | Auteur | Licence | Source |",
        "|---|---|---|---|---|",
    ]

    for conclusion, query in SEARCHES.items():
        info = search_image(query)
        image_url = info["thumburl"] or info["url"]
        ext = ".png" if info.get("mime") == "image/png" else ".jpg"
        output = OUT / f"{conclusion}{ext}"
        if not output.exists():
            download(image_url, output)
            time.sleep(1.5)

        metadata = info.get("extmetadata", {})
        author = metadata_value(metadata, "Artist") or "Wikimedia Commons"
        license_name = metadata_value(metadata, "LicenseShortName") or "Licence Commons"
        source = metadata_value(metadata, "DescriptionUrl")
        title = info["title"].replace("|", "-")

        lines.append(
            f"| {conclusion} | {title} | {author} | {license_name} | {source} |"
        )
        print(f"{conclusion}: {output.name} <- {title}")

    ATTRIBUTIONS.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
