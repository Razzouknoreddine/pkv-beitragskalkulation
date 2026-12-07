import pytest

pytest.importorskip("fastapi")
from fastapi.testclient import TestClient

from pkv_kalkulation import beispiel_rechnungsgrundlagen, bruttopraemie, nettopraemie
from pkv_kalkulation.api import app

client = TestClient(app)


def test_status():
    assert client.get("/").json()["dokumentation"] == "/docs"


def test_praemie_stimmt_mit_bibliothek_ueberein():
    daten = client.get("/praemie", params={"eintrittsalter": 30}).json()
    rg = beispiel_rechnungsgrundlagen()
    assert daten["nettopraemie_jahr"] == pytest.approx(nettopraemie(rg, 30), abs=0.01)
    assert daten["bruttopraemie_jahr"] == pytest.approx(bruttopraemie(rg, 30), abs=0.01)
    assert daten["gesetzlicher_zuschlag_10_prozent"] is True


def test_zins_ueber_hoechstrechnungszins_wird_abgelehnt():
    assert client.get("/praemie", params={"eintrittsalter": 30, "zins": 0.05}).status_code == 422


def test_beitragsanpassung_mit_bestand():
    daten = client.get(
        "/beitragsanpassung",
        params={
            "beobachtet": "9.2, 9.6, 10.0",
            "rechnungsmaessig": 9.0,
            "eintrittsalter": 30,
            "erreichtes_alter": 50,
        },
    ).json()
    assert daten["ausloesender_faktor"] == pytest.approx(1.2)
    assert daten["anpassung_erforderlich"] is True
    bestand = daten["bestand"]
    assert bestand["nettopraemie_neu_jahr"] > bestand["nettopraemie_alt_jahr"]


def test_beitragsanpassung_zu_wenig_werte():
    antwort = client.get("/beitragsanpassung", params={"beobachtet": "9.2", "rechnungsmaessig": 9})
    assert antwort.status_code == 422


def test_rueckstellung_und_tabelle():
    v = client.get("/alterungsrueckstellung", params={"eintrittsalter": 30}).json()
    assert v["rueckstellung_nach_alter"]["30"] == pytest.approx(0, abs=0.01)
    t = client.get("/tabelle", params={"von": 20, "bis": 60, "schritt": 20}).json()
    assert [z["eintrittsalter"] for z in t["tabelle"]] == [20, 40, 60]
