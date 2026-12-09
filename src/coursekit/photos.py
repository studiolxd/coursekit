"""Licensed photographs for the resources of a course (`coursekit media stock CODE ID --photos`), in every project, also without
creator: Pexels (`PEXELS_API_KEY`; its licence asks for no attribution) and the photographs of the Magnific catalogue (the
`MAGNIFIC_API_KEY` the project may already have; a premium resource asks for no attribution, a free one does). The providers
and their order are `media › photos`; a result that asks for no attribution always goes first. A taken photograph is
downloaded to `media/files/<id>.jpg` and the manifest records where it comes from and whether it must be credited: the
assembly puts the credit in its caption only then."""

from __future__ import annotations

import io
import json
import os
import re
import urllib.parse
from dataclasses import asdict, dataclass
from typing import Any, cast

from coursekit import http
from coursekit.i18n import t

PEXELS = "https://api.pexels.com/v1"
MAGNIFIC = "https://api.magnific.com/v1"
KEYS = {"pexels": "PEXELS_API_KEY", "magnific": "MAGNIFIC_API_KEY"}
NAMES = {"pexels": "Pexels", "magnific": "Magnific"}


class PhotoError(Exception):
    pass


@dataclass
class Photo:
    provider: str
    id: str
    title: str
    author: str
    author_url: str
    url: str           # its page
    preview: str       # a small image to look at
    download: str      # what is downloaded (empty: asked for when taken)
    license: str
    attribution: bool  # the licence asks for a credit next to it
    width: int = 0
    height: int = 0

    @property
    def ref(self) -> str:
        return f"{self.provider}:{self.id}"


def available(providers: list[str]) -> list[str]:
    """The providers of the list whose key is set."""
    return [p for p in providers if p in KEYS and os.environ.get(KEYS[p], "").strip()]


def _get(url: str, headers: dict) -> dict:
    try:
        return cast("dict", json.loads(http.request(url, headers=headers, timeout=60).body))
    except http.HttpError as exc:
        raise PhotoError(t("photos", "api_failed", provider=url.split("/")[2], status=exc.status, detail=exc.detail(200))) from None
    except http.NetworkError as exc:
        raise PhotoError(t("photos", "network_failed", reason=exc.reason)) from None


def search_pexels(term: str, language: str, limit: int, orientation: str | None) -> list[Photo]:
    params: dict[str, Any] = {"query": term, "per_page": limit, "locale": "es-ES" if language == "es" else "en-US"}
    if orientation:
        params["orientation"] = orientation
    data = _get(f"{PEXELS}/search?{urllib.parse.urlencode(params)}", {"Authorization": os.environ[KEYS["pexels"]].strip()})
    found = []
    for item in data.get("photos") or []:
        src = item.get("src") or {}
        found.append(Photo("pexels", str(item["id"]), str(item.get("alt") or ""), str(item.get("photographer") or ""),
                           str(item.get("photographer_url") or ""), str(item.get("url") or ""), str(src.get("medium") or ""),
                           str(src.get("large2x") or src.get("original") or ""), "Pexels License", False,
                           int(item.get("width") or 0), int(item.get("height") or 0)))
    return found


def _magnific_headers() -> dict:
    return {"x-magnific-api-key": os.environ[KEYS["magnific"]].strip(), "Accept-Language": "en-US"}


def search_magnific(term: str, language: str, limit: int, orientation: str | None) -> list[Photo]:
    params: dict[str, Any] = {"term": term, "limit": limit, "filters[content_type][photo]": 1}
    if orientation:
        params[f"filters[orientation][{orientation}]"] = 1
    data = _get(f"{MAGNIFIC}/resources?{urllib.parse.urlencode(params)}", _magnific_headers())
    found = []
    for item in data.get("data") or []:
        licenses = {str(lic.get("type")) for lic in item.get("licenses") or [] if lic.get("type")}
        premium = "premium" in licenses and "freemium" not in licenses
        author = item.get("author") or {}
        found.append(Photo("magnific", str(item["id"]), str(item.get("title") or ""), str(author.get("name") or author.get("slug") or ""),
                           str(author.get("url") or ""), str(item.get("url") or ""),
                           str(((item.get("image") or {}).get("source") or {}).get("url") or ""), "",
                           "premium" if premium else "freemium", not premium))
    return found


SEARCH = {"pexels": search_pexels, "magnific": search_magnific}


def search(providers: list[str], term: str, language: str, limit: int = 12, orientation: str | None = None,
           attribution: str = "avoid", wanted: Wanted | None = None) -> tuple[list[Photo], list[str]]:
    """The photographs of every provider with a key, and what failed: a provider that fails (an expired key, a provider down)
    is said and the others are searched; only when all fail is it an error. With `attribution: avoid` (the default), those
    that ask for no credit first. With `wanted`, those whose size is known and does not fit it are left out."""
    usable = available(providers)
    if not usable:
        raise PhotoError(t("photos", "no_provider", keys=", ".join(KEYS[p] for p in providers if p in KEYS)))
    found: list[Photo] = []
    failed: list[str] = []
    for name in usable:
        try:
            found += SEARCH[name](term, language, limit, orientation)
        except PhotoError as exc:
            failed.append(t("photos", "provider_failed", provider=NAMES[name], reason=str(exc)))
    if len(failed) == len(usable):
        raise PhotoError("; ".join(failed))
    if wanted is not None:
        found = [p for p in found if not wanted.misfit(p.width, p.height)]
    if attribution == "avoid":
        found.sort(key=lambda p: p.attribution)  # stable: each provider keeps its order of relevance
    return found, failed


ORIENTATIONS = ("landscape", "portrait", "square")
SIZE_RE = re.compile(r"(\d{3,5})\s*(?:px)?\s*[×xX]\s*(\d{3,5})")
RATIO_RE = re.compile(r"(?<![\d:])(\d{1,2})\s*:\s*(\d{1,2})(?![\d:])")
WIDTH_RE = re.compile(r"(\d{3,5})\s*px")


@dataclass
class Wanted:
    """What the specifications of a resource ask of its photograph: an orientation, a ratio (width / height) and a width."""
    orientation: str | None = None
    ratio: float | None = None
    width: int | None = None

    def misfit(self, width: int, height: int) -> str | None:
        """Why a photograph of that size does not fit (its orientation, or too small), or None (also when the size is unknown)."""
        if not width or not height:
            return None
        if self.orientation and shape(width, height) != self.orientation:
            return "orientation"
        if self.width and width < self.width:
            return "small"
        return None


def shape(width: float, height: float) -> str:
    ratio = width / height
    return "landscape" if ratio > 1.05 else "portrait" if ratio < 0.95 else "square"


def wanted(specs: str, words: dict | None = None, default_orientation: str | None = None) -> Wanted:
    """What `specs` (the specifications of the placeholder) asks: a size (1600 × 1067: its ratio, its orientation and its
    width), a ratio (3:2, width to height), a width (1600 px) and the words of the language for an orientation
    (`orientation_words`); a word that contradicts the ratio turns it (a vertical 3:2 is 2:3). Nothing said: the orientation
    of the configuration."""
    text = specs or ""
    out = Wanted()
    if size := SIZE_RE.search(text):
        out.width, out.ratio = int(size.group(1)), int(size.group(1)) / int(size.group(2))
    elif (ratio := RATIO_RE.search(text)) and int(ratio.group(1)) and int(ratio.group(2)):
        out.ratio = int(ratio.group(1)) / int(ratio.group(2))
    if not out.width and (width := WIDTH_RE.search(text)):
        out.width = int(width.group(1))
    lowered = text.casefold()
    said = next((o for o in ORIENTATIONS for w in (words or {}).get(o) or []
                 if re.search(rf"(?<!\w){re.escape(str(w).casefold())}(?!\w)", lowered)), None)
    if out.ratio and said in ("landscape", "portrait") and shape(out.ratio, 1) not in (said, "square"):
        out.ratio = 1 / out.ratio
    out.orientation = said or (shape(out.ratio, 1) if out.ratio else None) or default_orientation
    return out


def fit(body: bytes, want: Wanted) -> tuple[bytes, tuple[int, int], tuple[int, int]]:
    """The photograph cut to the ratio of the specifications (centred) and reduced to their width, when it is larger; its size
    before and after. Unchanged when the specifications ask neither."""
    from PIL import Image

    with Image.open(io.BytesIO(body)) as img:
        before = img.size
        out = img.convert("RGB") if img.mode not in ("RGB", "L") else img.copy()
    width, height = before
    if want.ratio and abs(width / height - want.ratio) / want.ratio > 0.02:
        if width / height > want.ratio:
            new_width = round(height * want.ratio)
            left = (width - new_width) // 2
            out = out.crop((left, 0, left + new_width, height))
        else:
            new_height = round(width / want.ratio)
            top = (height - new_height) // 2
            out = out.crop((0, top, width, top + new_height))
    if want.width and out.width > want.width:
        out = out.resize((want.width, round(out.height * want.width / out.width)), Image.Resampling.LANCZOS)
    if out.size == before:
        return body, before, before
    buffer = io.BytesIO()
    out.save(buffer, "JPEG", quality=90, optimize=True)
    return buffer.getvalue(), before, out.size


def download_url(photo_ref: str) -> tuple[str, dict]:
    """(what to download, what the manifest records) for `provider:id`."""
    provider, _, ident = photo_ref.partition(":")
    if provider not in SEARCH or not ident:
        raise PhotoError(t("photos", "bad_ref", ref=photo_ref))
    if not available([provider]):
        raise PhotoError(t("photos", "no_provider", keys=KEYS[provider]))
    if provider == "pexels":
        item = _get(f"{PEXELS}/photos/{urllib.parse.quote(ident)}", {"Authorization": os.environ[KEYS["pexels"]].strip()})
        src = item.get("src") or {}
        return str(src.get("large2x") or src.get("original") or ""), asdict(Photo(
            "pexels", ident, str(item.get("alt") or ""), str(item.get("photographer") or ""), str(item.get("photographer_url") or ""),
            str(item.get("url") or ""), "", "", "Pexels License", False))
    detail = _get(f"{MAGNIFIC}/resources/{urllib.parse.quote(ident)}", _magnific_headers()).get("data") or {}
    files = _get(f"{MAGNIFIC}/resources/{urllib.parse.quote(ident)}/download", _magnific_headers()).get("data")
    files = files[0] if isinstance(files, list) and files else files
    if not isinstance(files, dict) or not files.get("url"):
        raise PhotoError(t("photos", "no_file", ref=photo_ref))
    premium = bool(detail.get("premium"))
    author = detail.get("author") or {}
    return str(files["url"]), asdict(Photo("magnific", ident, str(detail.get("title") or ""),
                                           str(author.get("name") or author.get("slug") or ""), str(author.get("url") or ""),
                                           str(detail.get("url") or ""), "", "", "premium" if premium else "freemium", not premium))


def fetch(url: str) -> bytes:
    try:
        return http.request(url, agent="Mozilla/5.0 coursekit", timeout=120).body
    except http.HttpError as exc:
        raise PhotoError(t("photos", "network_failed", reason=f"{exc.status} {exc.reason}")) from None
    except http.NetworkError as exc:
        raise PhotoError(t("photos", "network_failed", reason=exc.reason)) from None


def credit(source: dict, words: dict) -> str:
    """The credit of a photograph whose licence asks for it, in the language of the course; empty otherwise."""
    if not source.get("attribution"):
        return ""
    provider = NAMES.get(str(source.get("provider")), str(source.get("provider") or ""))
    return str(words.get("photo_credit", "{author} ({provider})")).format(author=source.get("author") or provider, provider=provider)
