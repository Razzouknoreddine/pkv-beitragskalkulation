"""pkv_kalkulation – Beitragskalkulation in der privaten Krankenversicherung.

Lernprojekt zur Kalkulation nach Art der Lebensversicherung: Äquivalenzprinzip,
Alterungsrückstellung und Beitragsanpassung.

>>> from pkv_kalkulation import folie20_rechnungsgrundlagen, nettopraemie
>>> round(nettopraemie(folie20_rechnungsgrundlagen(), 0), 2)
675.65
"""

from .alterungsrueckstellung import (
    alterungsrueckstellung,
    alterungsrueckstellung_retrospektiv,
    bestandsrueckstellung,
    hat_negative_rueckstellung,
)
from .beitragsanpassung import (
    Anpassungspruefung,
    extrapolierter_grundkopfschaden,
    neue_nettopraemie,
    pruefe_beitragsanpassung,
)
from .daten import (
    beispiel_rechnungsgrundlagen,
    folie20_rechnungsgrundlagen,
    lade_rechnungsgrundlagen,
)
from .kommutation import berechne_kommutationswerte, leistungsbarwert, rentenbarwert
from .praemie import (
    STANDARD_ZUSCHLAEGE,
    Kostenzuschlaege,
    bruttopraemie,
    nettopraemie,
    normierte_nettopraemie,
    praemientabelle,
)
from .rechnungsgrundlagen import HOECHSTRECHNUNGSZINS, Rechnungsgrundlagen

__version__ = "0.1.0"

__all__ = [
    "HOECHSTRECHNUNGSZINS",
    "STANDARD_ZUSCHLAEGE",
    "Anpassungspruefung",
    "Kostenzuschlaege",
    "Rechnungsgrundlagen",
    "alterungsrueckstellung",
    "alterungsrueckstellung_retrospektiv",
    "beispiel_rechnungsgrundlagen",
    "berechne_kommutationswerte",
    "bestandsrueckstellung",
    "bruttopraemie",
    "extrapolierter_grundkopfschaden",
    "folie20_rechnungsgrundlagen",
    "hat_negative_rueckstellung",
    "lade_rechnungsgrundlagen",
    "leistungsbarwert",
    "nettopraemie",
    "neue_nettopraemie",
    "normierte_nettopraemie",
    "praemientabelle",
    "pruefe_beitragsanpassung",
    "rentenbarwert",
]
