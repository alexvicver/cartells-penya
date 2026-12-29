# -*- coding: utf-8 -*-
"""
Publica un cartell ja fet a Facebook i Instagram. Nomes s'executa quan l'Alex
respon "publica" a l'avis (vore .github/workflows/publica.yml).

    python publica.py AAAA-MM-DD [--prova]

Claus (secrets de GitHub; si en falta una, eixa xarxa se salta):
    FB_PAGE_TOKEN   token de la pagina de Facebook
    IG_TOKEN        token d'usuari de sistema del portafolis PB La Vilavella (no caduca)

Escriu resposta.md amb el que ha passat. No publica mai dos vegades el mateix.
"""

import argparse
import json
import os
import pathlib
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timezone

sys.dont_write_bytecode = True
import cartell  # noqa: E402

ACI = pathlib.Path(__file__).resolve().parent
PARTITS = ACI / "docs" / "p"
FB = "https://graph.facebook.com/v27.0"
IG = "https://graph.instagram.com/v27.0"
PAGINA_FB = "1479988132317303"   # facebook.com/penyabarcelonista.lavilavella
COMPTE_IG = "17841473986884282"  # @penyabarcelonistalavilavella


def crida(url, dades=None, **params):
    """GET amb params o POST amb dades. Els errors no ensenyen mai la clau."""
    if dades is None:
        url += "?" + urllib.parse.urlencode(params)
        cos = None
    else:
        cos = urllib.parse.urlencode(dades).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=cos), timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try:
            missatge = json.load(e)["error"]["message"]
        except Exception:
            missatge = "sense detall"
        raise RuntimeError("Meta ha dit que no (%s): %s" % (e.code, missatge)) from None


def facebook(clau, imatge, text):
    r = crida("%s/%s/photos" % (FB, PAGINA_FB), {"url": imatge, "caption": text, "access_token": clau})
    return r.get("post_id") or r["id"]


def compte_ig(clau):
    """(servidor, id del compte). Les claus "IG..." son de l'entrada directa d'Instagram;
    les altres son d'usuari de sistema del portafolis i van per graph.facebook.com."""
    if clau.startswith("IG"):
        return IG, crida(IG + "/me", fields="user_id", access_token=clau)["user_id"]
    return FB, COMPTE_IG


def instagram(clau, imatge, text, espera=10):
    api, usuari = compte_ig(clau)
    caixa = crida("%s/%s/media" % (api, usuari), {"image_url": imatge, "caption": text, "access_token": clau})["id"]
    for _ in range(30):
        estat = crida("%s/%s" % (api, caixa), fields="status_code", access_token=clau)["status_code"]
        if estat == "FINISHED":
            break
        if estat in ("ERROR", "EXPIRED"):
            raise RuntimeError("Instagram no ha acceptat la imatge (%s)." % estat)
        time.sleep(espera)
    return crida("%s/%s/media_publish" % (api, usuari), {"creation_id": caixa, "access_token": clau})["id"]


XARXES = [("Facebook", "FB_PAGE_TOKEN", facebook), ("Instagram", "IG_TOKEN", instagram)]


def encara_val(dia):
    """(se_pot_publicar, avis) mirant que el partit no haja passat ni canviat."""
    if dia < cartell.hora_madrid(datetime.now(timezone.utc)).date():
        return False, "El partit ja ha passat."
    apuntat = PARTITS / (dia.isoformat() + ".avisat.json")
    if not apuntat.exists():
        return True, ""
    hora = json.loads(apuntat.read_text(encoding="utf-8"))[3]
    try:
        pagina = cartell.baixa(cartell.URL_CALENDARI).decode("utf-8", "replace")
        p = next((x for x in cartell.llig_calendari(pagina) if x["dia"] == dia), None)
    except Exception:
        return True, "No he pogut tornar a mirar l'hora al calendari."
    if p is None or p["inici"] is None or p["inici"].strftime("%H:%M") != hora:
        return False, "El calendari ha canviat des que vaig fer el cartell: no el publique."
    return True, ""


def publica(dia, prova, web):
    """Torna (linies de resposta, tot_be)."""
    nom = dia.isoformat()
    imatge = "%s/p/%s.jpg" % (web, nom)
    fitxer_text = PARTITS / (nom + ".txt")
    if not fitxer_text.exists() or not (PARTITS / (nom + ".jpg")).exists():
        return ["No trobe el cartell d'eixe dia."], False
    text = fitxer_text.read_text(encoding="utf-8").strip()
    claus = {x: os.environ.get(x, "").strip() for _, x, _f in XARXES}

    if prova:
        return (["PROVA: no he publicat res. Amb un avís de veritat publicaria:", ""] +
                ["- %s: %s" % (x, "clau posada" if claus[c] else "falta la clau") for x, c, _f in XARXES] +
                ["", imatge]), True

    val, avis = encara_val(dia)
    if not val:
        return [avis], False
    linies = ["⚠️ " + avis] if avis else []
    fet_a = PARTITS / (nom + ".publicat.json")
    fet = json.loads(fet_a.read_text(encoding="utf-8")) if fet_a.exists() else {}
    be = True
    for xarxa, variable, funcio in XARXES:
        if xarxa in fet:
            linies.append("✔ %s: ja estava publicat." % xarxa)
        elif not claus[variable]:
            linies.append("➖ %s: falta la clau, compartix-lo a mà: %s/?d=%s" % (xarxa, web, nom))
            be = False
        else:
            try:
                fet[xarxa] = funcio(claus[variable], imatge, text)
                fet_a.write_text(json.dumps(fet), encoding="utf-8")
                linies.append("✅ %s: publicat." % xarxa)
            except Exception as e:
                linies.append("❌ %s: %s" % (xarxa, e))
                be = False
    return linies, be


def comprova():
    """Pregunta a Meta de qui es cada clau. No publica res."""
    linies, be = [], True
    for xarxa, variable, camp in [("Facebook", "FB_PAGE_TOKEN", "name"), ("Instagram", "IG_TOKEN", "username")]:
        clau = os.environ.get(variable, "").strip()
        if not clau:
            linies.append("➖ %s: encara no hi ha clau." % xarxa)
            continue
        try:
            if xarxa == "Instagram":
                api, usuari = compte_ig(clau)
                url = "%s/%s" % (api, "me" if api == IG else usuari)
            else:
                url = FB + "/me"
            linies.append("✅ %s: la clau és de «%s»." % (xarxa, crida(url, fields=camp, access_token=clau)[camp]))
        except Exception as e:
            linies.append("❌ %s: %s" % (xarxa, e))
            be = False
    return linies, be


def main():
    a = argparse.ArgumentParser()
    a.add_argument("data", help="AAAA-MM-DD, o 'comprova' per a mirar les claus")
    a.add_argument("--prova", action="store_true")
    args = a.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    usuari, repo = os.environ.get("GITHUB_REPOSITORY", "alexvicver/cartells-penya").split("/")
    if args.data == "comprova":
        linies, be = comprova()
        args.prova = True
    else:
        linies, be = publica(date.fromisoformat(args.data), args.prova, "https://%s.github.io/%s" % (usuari, repo))
    (ACI / "resposta.md").write_text("\n".join(linies) + "\n", encoding="utf-8")
    print("\n".join(linies))
    if args.data == "comprova" and not be:
        sys.exit(1)
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write("tancar=%s\n" % str(be and not args.prova).lower())


if __name__ == "__main__":
    main()
