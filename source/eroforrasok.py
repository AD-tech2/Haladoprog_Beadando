from pathlib import Path


ASSETS = Path(__file__).resolve().parent.parent / "assets"


def asset(nev):
    return str(ASSETS / nev)
