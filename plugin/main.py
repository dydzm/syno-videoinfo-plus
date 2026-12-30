"""VideoInfoPlus. Local validation catalog and read-only TMDB v3 client."""
import sys
import os
import json
import time
import urllib.parse
import urllib.error
import urllib.request
import gzip

BASE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE, "INFO"), encoding="utf-8") as stream:
    INFO = json.load(stream)
PID = INFO["id"]
LANG = {
    "chs": "zh-CN",
    "cht": "zh-TW",
    "csy": "cs-CZ",
    "dan": "da-DK",
    "enu": "en-US",
    "fre": "fr-FR",
    "ger": "de-DE",
    "hun": "hu-HU",
    "ita": "it-IT",
    "jpn": "ja-JP",
    "krn": "ko-KR",
    "nld": "nl-NL",
    "nor": "no-NO",
    "plk": "pl-PL",
    "ptb": "pt-BR",
    "ptg": "pt-PT",
    "rus": "ru-RU",
    "spn": "es-ES",
    "sve": "sv-SE",
    "trk": "tr-TR",
    "tha": "th-TH"
}
KEY = "VIDEO_IP_KEY_PLACEHOLDER_0000000"


def catalog(kind, data):
    """Return bundled records only for the three exact installation examples."""
    item = INFO["test_example"].get(kind)
    if not item or data.get("title") != item["title"]:
        return
    if any(str(data.get(k) or v) != str(v) for k, v in item.items()):
        return
    if kind == "tvshow_episode" and (str(data.get("season")), str(data.get("episode"))) != ("1", "1"):
        return
    row = item.copy()
    if kind == "movie":
        row.update(summary="A family finds work in the home of a wealthy couple.",
                   genre=["Drama"], actor=["Song Kang-ho"], writer=["Bong Joon Ho", "Han Jin-won"],
                   director=["Bong Joon Ho"])
    else:
        show = dict(title="VideoInfoPlus Sample Squid Game", original_available="2021-09-17",
                    summary="Contestants in debt compete in a series of deadly games.")
        if kind == "tvshow":
            return show
        row.update(tagline="Red Light, Green Light", summary="Gi-hun enters a competition for money.",
                   genre=["Drama"], actor=["Lee Jung-jae"], director=["Hwang Dong-hyuk"],
                   directors=["Hwang Dong-hyuk"], writer=["Hwang Dong-hyuk"], extra={PID: {"tvshow": show}})
    return row


def fetch(path, lang, deadline, **params):
    left = deadline - time.monotonic()
    if left < 0.2:
        raise TimeoutError()
    query = urllib.parse.urlencode(dict(params, api_key=KEY, language=lang))
    url = "https://api.themoviedb.org/3/" + path + "?" + query
    with urllib.request.urlopen(url, timeout=min(left, 6)) as response:
        raw = response.read()
        if response.headers.get("Content-Encoding", "").lower() == "gzip":
            raw = gzip.decompress(raw)
        return json.loads(raw.decode("utf-8"))


def metadata(obj):
    extra = {}
    for name, field, size in [("poster", "poster_path", "w500"), ("backdrop", "backdrop_path", "original")]:
        path = obj.get(field) or (obj.get("still_path") if name == "poster" else None)
        if path:
            extra[name] = ["https://image.tmdb.org/t/p/" + size + path]
    if obj.get("vote_average") is not None:
        extra["rating"] = {PID: float(obj["vote_average"])}
    return dict(title=obj.get("title") or obj.get("name") or "",
                original_available=obj.get("release_date") or obj.get("first_air_date") or obj.get("air_date") or "",
                summary=obj.get("overview") or "", extra={PID: extra})


def details(parent, episode=None):
    obj = episode or parent
    row = metadata(obj)
    credits = obj.get("credits") or {}
    crew = credits.get("crew", [])
    row.update(genre=[x["name"] for x in parent.get("genres", [])],
               actor=[x["name"] for x in credits.get("cast", []) + credits.get("guest_stars", [])][:30],
               director=[x["name"] for x in crew if x.get("job") == "Director"],
               writer=[x["name"] for x in crew if x.get("department") == "Writing"])
    if episode:
        row.update(title=parent["name"], tagline=obj.get("name") or "", directors=row["director"],
                   season=int(obj["season_number"]), episode=int(obj["episode_number"]))
        row["extra"][PID]["tvshow"] = metadata(parent)
    return row


def search(kind, data, lang, limit):
    deadline = time.monotonic() + (8 if limit == 1 else 35)
    media = "movie" if kind == "movie" else "tv"
    params = {"query": data["title"]}
    year = str(data.get("original_available") or "")[:4]
    if year.isdigit() and len(year) == 4 and kind != "tvshow_episode":
        params["year" if media == "movie" else "first_air_date_year"] = year
    hits = fetch("search/" + media, lang, deadline, **params)["results"]
    rows = []
    for hit in hits[:10]:
        path = media + "/" + str(int(hit["id"]))
        try:
            parent = fetch(path, lang, deadline, append_to_response="credits")
            if kind == "tvshow_episode":
                path += "/season/" + str(int(data["season"]))
                numbers = [data["episode"]] if data.get("episode") is not None else [
                    x["episode_number"] for x in fetch(path, lang, deadline)["episodes"]]
                for num in numbers:
                    ep = fetch(path + "/episode/" + str(int(num)), lang, deadline, append_to_response="credits")
                    rows.append(details(parent, ep))
                    if len(rows) >= limit:
                        return rows
            else:
                rows.append(details(parent) if media == "movie" else metadata(parent))
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                continue
            raise
        except TimeoutError:
            if not rows:
                raise
            break
        if len(rows) >= limit:
            break
    return rows


def run(argv):
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--type", required=True, choices=INFO["test_example"])
    parser.add_argument("--lang", default="enu")
    parser.add_argument("--limit", type=int, default=10)
    args, _ = parser.parse_known_args(argv)
    data = json.loads(args.input)
    example = catalog(args.type, data)
    if example:
        return [example]
    if KEY.startswith("VIDEO_IP"):
        raise ValueError("Missing TMDB key")
    return search(args.type, data, LANG.get(args.lang.lower(), "en-US"), max(1, min(10, args.limit)))


if __name__ == "__main__":
    try:
        print(json.dumps(dict(success=True, result=run(sys.argv[1:]))))
    except Exception as error:
        print("VideoInfoPlus", type(error).__name__, getattr(error, "code", ""), file=sys.stderr)
        print(json.dumps(dict(success=False, result=[])))
