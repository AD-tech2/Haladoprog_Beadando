import pygame

JATEK_MERET = (1920, 1080)
JATEKIDO_MP = 120
SZIMULACIO_FPS = 60

REFERENCIA_MERET = (1600, 900)
MIN_ABLAK_MERET = (800, 500)


def kezdo_ablak_meret():
    """A kijelzőhöz igazodó, 16:9 arányú kezdő ablakméret meghatározása."""
    try:
        meretek = pygame.display.get_desktop_sizes()
        dw, dh = meretek[0]
    except (pygame.error, IndexError, TypeError):
        return (1280, 720)

    if dw < MIN_ABLAK_MERET[0] or dh < MIN_ABLAK_MERET[1]:
        return (1280, 720)

    max_w = min(REFERENCIA_MERET[0], int(dw * 0.85))
    max_h = min(REFERENCIA_MERET[1], int(dh * 0.82))
    w = min(max_w, int(max_h * 16 / 9))
    h = round(w * 9 / 16)

    w = max(MIN_ABLAK_MERET[0], w)
    h = max(MIN_ABLAK_MERET[1], h)
    return (w, h)


def vilag_zoom(szelesseg, magassag):
    """A referencia nézethez képest számolt egységes kamera-nagyítás."""
    return min(szelesseg / REFERENCIA_MERET[0], magassag / REFERENCIA_MERET[1])


def kamera_eltolas(hajo_poz, szelesseg, magassag, zoom):
    """A hajó közepére igazított világkoordináta-eltolás és látható méret."""
    vis_w = szelesseg / zoom
    vis_h = magassag / zoom
    cam_x = hajo_poz.x - vis_w / 2
    cam_y = hajo_poz.y - vis_h / 2
    return cam_x, cam_y, vis_w, vis_h


def ablak_letrehoz(meret=None, teljes_kepernyo=False):
    """Ablakos (átméretezhető) vagy natív teljes képernyős megjelenítés létrehozása."""
    if teljes_kepernyo:
        return pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    w, h = meret or kezdo_ablak_meret()
    w = max(MIN_ABLAK_MERET[0], int(w))
    h = max(MIN_ABLAK_MERET[1], int(h))
    return pygame.display.set_mode((w, h), pygame.RESIZABLE)
