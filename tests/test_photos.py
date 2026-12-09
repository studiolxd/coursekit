import io

import pytest
from PIL import Image

from coursekit import photos
from coursekit.cli import main
from tests.test_assemble import course  # noqa: F401 — the approved sample course fixture

WORDS = {"landscape": ["horizontal"], "portrait": ["vertical"], "square": ["cuadrada"]}


def jpeg(width, height):
    buffer = io.BytesIO()
    Image.new("RGB", (width, height), "white").save(buffer, "JPEG")
    return buffer.getvalue()


def photo(provider, ident, width=0, height=0):
    return photos.Photo(provider, ident, "t", "a", "", "", "", "", "lic", False, width, height)


def test_what_the_specifications_ask():
    w = photos.wanted("Horizontal 3:2, 1600 px", WORDS)
    assert (w.orientation, round(w.ratio, 2), w.width) == ("landscape", 1.5, 1600)
    w = photos.wanted("1600 × 1067.", WORDS)
    assert (w.orientation, w.width) == ("landscape", 1600)
    assert photos.wanted("vertical 3:2", WORDS).ratio == pytest.approx(2 / 3)
    assert photos.wanted("Foto de la situación", WORDS, "square").orientation == "square"
    assert photos.wanted("", WORDS).orientation is None


def test_a_provider_that_fails_does_not_hide_the_others(monkeypatch):
    monkeypatch.setenv("PEXELS_API_KEY", "k")
    monkeypatch.setenv("MAGNIFIC_API_KEY", "k")

    def down(*_):
        raise photos.PhotoError("api.magnific.com answered 401: expired")

    monkeypatch.setitem(photos.SEARCH, "magnific", down)
    monkeypatch.setitem(photos.SEARCH, "pexels", lambda *_: [photo("pexels", "1", 1600, 1067), photo("pexels", "2", 1067, 1600),
                                                               photo("pexels", "3", 800, 533)])
    found, failed = photos.search(["pexels", "magnific"], "oficina", "es", wanted=photos.wanted("1600 × 1067", WORDS))
    assert [p.ref for p in found] == ["pexels:1"]  # the portrait one and the small one are left out
    assert len(failed) == 1 and "Magnific" in failed[0] and "expired" in failed[0]
    monkeypatch.setitem(photos.SEARCH, "pexels", down)
    with pytest.raises(photos.PhotoError):
        photos.search(["pexels", "magnific"], "oficina", "es")


def test_a_photograph_is_fitted_to_its_specifications_and_one_of_another_orientation_is_refused(course, monkeypatch, capsys):  # noqa: F811
    assert main(["media", "extract", "PWD"]) == 0  # the infographic of the sample asks for 1600 × 900
    monkeypatch.setenv("PEXELS_API_KEY", "k")
    source = {"provider": "pexels", "id": "1", "title": "t", "author": "a", "author_url": "", "url": "", "license": "lic",
              "attribution": False}
    monkeypatch.setattr(photos, "download_url", lambda ref: ("https://example.com/p.jpg", source))
    monkeypatch.setattr(photos, "fetch", lambda url: jpeg(900, 1600))
    capsys.readouterr()
    assert main(["media", "stock", "PWD", "U1-S2-M1", "--photos", "--take", "pexels:1"]) == 1
    assert "landscape" in capsys.readouterr().err
    assert not (course / "media" / "files" / "U1-S2-M1.jpg").exists()

    monkeypatch.setattr(photos, "fetch", lambda url: jpeg(3000, 2000))
    assert main(["media", "stock", "PWD", "U1-S2-M1", "--photos", "--take", "pexels:1"]) == 0
    assert "3000×2000 → 1600×900" in capsys.readouterr().out
    with Image.open(course / "media" / "files" / "U1-S2-M1.jpg") as img:
        assert img.size == (1600, 900)


def test_an_illustration_drawn_in_black_is_recoloured_to_the_brand(course, capsys):  # noqa: F811
    from tests.test_media import import_theme

    import_theme(course)
    assert main(["media", "extract", "PWD"]) == 0
    files = course / "media" / "files"
    files.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (40, 20), "white")
    img.paste((0, 0, 0), (0, 0, 20, 20))
    img.save(files / "U1-S2-M1.jpg", "JPEG")
    assert main(["media", "set", "PWD", "U1-S2-M1", "--file", "media/files/U1-S2-M1.jpg"]) == 0
    capsys.readouterr()
    assert main(["media", "recolour", "PWD", "U1-S2-M1", "--color", "#1f4e79"]) == 0
    assert "#1f4e79" in capsys.readouterr().out
    with Image.open(files / "U1-S2-M1.png") as out:
        dark, light = out.convert("RGB").getpixel((5, 10)), out.convert("RGB").getpixel((35, 10))
    assert all(abs(a - b) <= 8 for a, b in zip(dark, (0x1F, 0x4E, 0x79), strict=True))
    assert min(light) > 240
    assert (files / "U1-S2-M1.source.jpg").exists() and not (files / "U1-S2-M1.jpg").exists()
    # again, with another ink: from the original, not from the recoloured one
    assert main(["media", "recolour", "PWD", "U1-S2-M1", "--color", "#7a1f1f"]) == 0
    with Image.open(files / "U1-S2-M1.png") as out:
        assert all(abs(a - b) <= 8 for a, b in zip(out.convert("RGB").getpixel((5, 10)), (0x7A, 0x1F, 0x1F), strict=True))
    assert main(["media", "recolour", "PWD", "U1-S2-M1", "--color", "nope"]) == 1
