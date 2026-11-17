from pathlib import Path


ASSETS = Path(__file__).resolve().parent.parent / "assets"


def asset(nev):
    """A képek elérése független az indítás munkakönyvtárától."""
    return str(ASSETS / nev)
