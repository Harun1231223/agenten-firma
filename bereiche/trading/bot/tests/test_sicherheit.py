"""S14 Schluessel (git-Pruefungen), S16 Dashboard-Hinweis, Live-Sperre."""
import pathlib
import re
import shutil
import subprocess

import pytest

BOT = pathlib.Path(__file__).resolve().parent.parent
REPO = BOT.parents[2]
git = shutil.which("git")


def _git(*a):
    return subprocess.run([git, "-C", str(REPO), *a], capture_output=True, text=True)


@pytest.mark.skipif(not git, reason="git nicht gefunden")
@pytest.mark.parametrize("datei", ["bereiche/trading/bot/.env", "bereiche/trading/bot/STOP",
                                   "bereiche/trading/bot/.venv/x", "bereiche/trading/bot/NOTSTOPP.json",
                                   "bereiche/trading/bot/NEUSTART-FREIGABE", "bereiche/trading/bot/daten/j.db"])
def test_S14_geheimes_und_laufzeitdateien_sind_in_gitignore(datei):
    assert _git("check-ignore", "-q", datei).returncode == 0, datei


@pytest.mark.skipif(not git, reason="git nicht gefunden")
def test_S14_env_example_ist_nicht_ignoriert_und_hat_nur_platzhalter():
    assert _git("check-ignore", "-q", "bereiche/trading/bot/.env.example").returncode != 0
    t = (BOT / ".env.example").read_text(encoding="utf-8")
    assert "hier_paper" in t and re.search(r"NTFY_TOPIC=\s*$", t, re.M)


@pytest.mark.skipif(not git, reason="git nicht gefunden")
def test_S14_kein_schluessel_in_der_git_historie():
    """Sucht in allen Commits und im Arbeitsbaum nach echten Alpaca-Schluessel-Mustern."""
    muster = r"(PK|AK|CK)[A-Z0-9]{18}\b|APCA-API-SECRET-KEY['\"]?\s*[:=]\s*['\"][A-Za-z0-9]{20,}"
    hist = _git("log", "--all", "-G", muster, "--format=%h")
    assert hist.stdout.strip() == "", f"Treffer in Commits: {hist.stdout}"
    for p in BOT.rglob("*"):
        if p.is_file() and ".venv" not in p.parts and p.name != ".env" and p.suffix in {".py", ".md", ".example", ".txt"} \
                and p.name != "test_sicherheit.py":
            assert not re.search(muster, p.read_text(encoding="utf-8", errors="ignore")), p


def test_S14_live_zugang_gesperrt_kein_orderpfad_zum_broker():
    """Kein Code sendet Orders an einen Broker: keine /v2/orders-Aufrufe, kein Live-Host, kein Live-Schalter."""
    code = "\n".join(p.read_text(encoding="utf-8") for p in (BOT / "tradingbot").glob("*.py"))
    assert "/v2/orders" not in code
    assert not re.search(r"(?<!paper-)api\.alpaca\.markets", code)
    assert not re.search(r"\b(LIVE|live)_?(SCHALTER|SWITCH|MODE|MODUS)\b", code)
    from tradingbot.konstanten import Modus
    assert not any("live" in m.value or "echt" in m.value for m in Modus)


def test_keine_verbotenen_produkte_im_code():
    """Keine Hebel-/Margin-/Short-/Derivate-Funktionen im Bot-Code (nur als Blockier-Namen erlaubt)."""
    code = "\n".join(p.read_text(encoding="utf-8") for p in (BOT / "tradingbot").glob("*.py")).lower()
    for wort in ("leverage", "short_sell", "leerverkauf_ausfuehren", "margin_kauf", "interest_rate"):
        assert wort not in code


def test_S16_dashboard_zeigt_keine_bot_geheimnisse():
    """Das Dashboard liest nur data/trading.json. Prueft, dass dort keine Schluessel/Kontodaten-Felder stehen."""
    j = REPO / "data" / "trading.json"
    if not j.exists():
        pytest.skip("data/trading.json fehlt")
    t = j.read_text(encoding="utf-8").lower()
    for wort in ("secret", "apikey", "api_key", "iban", "kontonummer", "ntfy_topic", "passwort"):
        assert wort not in t
