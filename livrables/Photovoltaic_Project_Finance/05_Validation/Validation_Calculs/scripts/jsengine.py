"""Enveloppe Python du pont Node vers le moteur de l'application (lecture seule)."""
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent          # racine du depot site-projet5
BRIDGE = HERE / "jsengine.mjs"

# parametres par defaut de l'interface (curseurs de src/30-dashboard.html)
BASE = dict(kwc=2000, prodspec=1950, pr=0.82, capex=8000, conso=8e6, tarif=0.8418,
            chocp=0, choct=0, chocc=0, choci=0, chocom=0)


def _call(req):
    r = subprocess.run(["node", str(BRIDGE)], input=json.dumps(req), capture_output=True,
                       text=True, encoding="utf-8", cwd=str(ROOT))
    if r.returncode != 0:
        raise RuntimeError(r.stderr)
    out = json.loads(r.stdout)
    if "__NONFINITE__" in r.stdout:
        raise ValueError("valeur non finie renvoyee par le moteur")
    return out


def constants():
    return _call({"op": "constants"})


def batch(items, fields=None):
    """items : liste de {p, sc} ; sc = {index, over} ou scenario complet. Renvoie une liste de dict."""
    return _call({"op": "batch", "items": items, "fields": fields})


def run(p=None, sc=0, over=None, fields=None):
    pp = dict(BASE)
    pp.update(p or {})
    return batch([{"p": pp, "sc": {"index": sc, "over": over or {}}}], fields)[0]


def classement(p=None):
    pp = dict(BASE)
    pp.update(p or {})
    return _call({"op": "classement", "p": pp})
