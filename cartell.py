# -*- coding: utf-8 -*-
"""
Generador dels cartells de partit de la Penya Barcelonista La Vilavella.

Llig el calendari de fcbarcelona.cat, mira el canal de TV quan cal (Copa i
Supercopa) i fa el cartell 1080x1080 i el text per a la publicacio.

    python cartell.py                     el partit de DEMA
    python cartell.py --data 2027-01-02   el partit d'eixe dia
    python cartell.py --proxim            el proxim partit

Deixa a cartells/ :  AAAA-MM-DD.png, AAAA-MM-DD.txt i AAAA-MM-DD.json
i imprimix el mateix JSON. "estat" pot ser:
    cartell       fet (mira "avisos")
    obert         el fan en obert: no hi ha cartell
    sense_hora    hora per confirmar: no hi ha cartell
    desconeguda   competicio que no conec: no hi ha cartell
    sense_partit  no hi ha cap partit
    error         la web falla o ha canviat (eixida amb codi 1)

Per a provar sense internet: --calendari fitxer.html  --tv fitxer.html
Requisits: Python, Pillow i Google Chrome.
"""

import argparse
import html
import json
import pathlib
import re
import sys
import time
import urllib.request
from datetime import date, datetime, timedelta, timezone

sys.dont_write_bytecode = True
import dissenys  # noqa: E402

ACI = pathlib.Path(__file__).resolve().parent
URL_CALENDARI = "https://www.fcbarcelona.cat/ca/futbol/primer-equip/calendari"
URL_TV = "https://www.futbolenlatv.es/equipo/fc-barcelona"
URL_ESCUT = "https://resources.fcbarcelona.pulselive.com/badges/club/114/%s@x2.png"

MINUTS_ABANS = 15

# tros de l'adreca del partit -> (nom al cartell, cal mirar la TV)
# L'ordre importa: "supercopa" abans que "copa".
COMPETICIONS = [
    ("-supercopa-despanya-", "Supercopa d'Espanya", True),
    ("-copa-del-rei-", "Copa del Rei", True),
    ("-la-liga-", "Lliga", False),
    ("-lliga-de-campions-", "Champions League", False),
]
AMISTOSOS = ("amistos", "gamper")

EN_OBERT = re.compile(r"^(la ?1\b|la ?2\b|tve|rtve|teledeporte|tv3|esport ?3|[aà] punt|cuatro|telecinco|"
                      r"antena ?3|la ?sexta)", re.I)

NOMS = {
    "FC Barcelona": "Barça", "Sporting Lisbon": "Sporting de Portugal",
    "Atlético Madrid": "Atlético de Madrid", "Elche": "Elx", "Valencia CF": "València",
    "Villarreal": "Vila-real", "Levante": "Llevant", "Málaga": "Màlaga", "Celta de Vigo": "Celta",
    "Deportivo de La Coruña": "Deportivo", "Real Betis": "Betis", "Como 1907": "Como",
}
DIES = ["Dilluns", "Dimarts", "Dimecres", "Dijous", "Divendres", "Dissabte", "Diumenge"]
MESOS = ["gener", "febrer", "març", "abril", "maig", "juny", "juliol", "agost", "setembre",
         "octubre", "novembre", "desembre"]


class ErrorWeb(Exception):
    pass


def hora_madrid(utc):
    """Passa d'UTC a l'hora peninsular (estiu: ultim diumenge de marc a ultim d'octubre)."""
    def canvi(mes):
        d = datetime(utc.year, mes, 31, 1, tzinfo=timezone.utc)
        return d - timedelta(days=(d.weekday() + 1) % 7)
    return utc + timedelta(hours=2 if canvi(3) <= utc < canvi(10) else 1)


def des_de_ms(ms):
    return hora_madrid(datetime.fromtimestamp(int(ms) / 1000, timezone.utc))


def baixa(url, intents=3, espera=20):
    peticio = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    for n in range(1, intents + 1):
        try:
            with urllib.request.urlopen(peticio, timeout=40) as r:
                return r.read()
        except OSError as e:
            if n == intents:
                raise ErrorWeb("%s ha fallat %d vegades: %s" % (url, n, e)) from None
            time.sleep(espera)


def busca(patro, text):
    m = re.search(patro, text, re.S)
    return html.unescape(m.group(1)).strip() if m else ""


def llig_calendari(pagina):
    partits = {}
    for bloc in pagina.split('<li class="fixture-result-list__fixture"')[1:]:
        ident = busca(r'data-fixture-id="(\d+)"', bloc)
        if ident in partits:          # la pagina repetix el llistat per a mobil
            continue
        data_ms = busca(r'data-fixture-date="(\d+)"', bloc)
        inici_ms = busca(r'data-kickoff="(\d+)"', bloc)
        casa = busca(r'name--home">([^<]*)', bloc)
        fora = busca(r'name--away">([^<]*)', bloc)
        escuts = re.findall(r'src="[^"]*badges/club/\d+/([A-Z0-9]+)\.png', bloc)
        adreca = busca(r'href="(/ca/partits/[^"]+)"', bloc)
        if not (ident and data_ms and casa and fora and adreca and len(escuts) >= 2):
            continue
        partits[ident] = dict(
            inici=des_de_ms(inici_ms) if inici_ms else None,
            dia=des_de_ms(inici_ms or data_ms).date(),
            casa=casa, fora=fora, escut_casa=escuts[0], escut_fora=escuts[-1],
            ronda=busca(r'__stage">([^<]*)', bloc), adreca=adreca)
    if not partits:
        raise ErrorWeb("No he trobat cap partit al calendari: la web ha canviat o no respon be.")
    return sorted(partits.values(), key=lambda p: p["dia"])


def canals_tv(pagina, dia):
    """Canals del partit del primer equip eixe dia; [] si la guia no el porta."""
    marca = dia.strftime("%d/%m/%Y")
    for taula in re.findall(r"<table[^>]*tablaPrincipal.*?</table>", pagina, re.S):
        for jornada in taula.split('class="cabeceraTabla')[1:]:
            if marca not in jornada[:200]:
                continue
            for fila in jornada.split("</tr>"):
                if 'title="FC Barcelona"' in fila:
                    llista = busca(r'<ul class="listaCanales">(.*?)</ul>', fila)
                    return re.findall(r'<li[^>]*title="([^"]+)"', llista)
    return []


def escut(codi):
    desti = ACI / "recursos" / "escuts" / (codi + ".png")
    if not desti.exists():
        dades = baixa(URL_ESCUT % codi)
        if not dades.startswith(b"\x89PNG"):
            raise ErrorWeb("L'escut %s no s'ha pogut baixar." % codi)
        desti.parent.mkdir(parents=True, exist_ok=True)
        desti.write_bytes(dades)
    return codi


def text_post(c):
    return ("⚽ Vine a la penya!\n\n"
            "🏆 {competicio}{ronda}\n"
            "{casa} – {fora}\n"
            "📅 {dia_setmana} {data_text}, {hora} h\n"
            "🚪 Obrim la seu a les {obrim} h\n\n"
            "Força Barça! 💙❤️\n").format(**dict(c, ronda=" · " + c["ronda"] if c["ronda"] else ""))


def prepara(p, font_tv, sortida):
    """Del partit del calendari al cartell. Torna el diccionari de resultat."""
    casa, fora = NOMS.get(p["casa"], p["casa"]), NOMS.get(p["fora"], p["fora"])
    res = dict(data=p["dia"].isoformat(), casa=casa, fora=fora, ronda=p["ronda"], avisos=[])
    comp = next((c for c in COMPETICIONS if c[0] in p["adreca"]), None)
    if comp is None:
        if any(a in p["adreca"] for a in AMISTOSOS):
            return dict(res, estat="sense_partit", avisos=["Amistós: no es fa cartell."])
        return dict(res, estat="desconeguda",
                    avisos=["No conec la competició d'aquest partit: " + p["adreca"]])
    _, nom_comp, mirar_tv = comp
    res["competicio"] = nom_comp
    if p["inici"] is None:
        return dict(res, estat="sense_hora", avisos=["Hora per confirmar: encara no es fa cartell."])

    if mirar_tv:
        try:
            canals = [c for c in canals_tv(font_tv(), p["dia"]) if "confirmar" not in c.lower()]
        except Exception as e:  # la guia de TV no ha d'impedir el cartell
            canals = []
            res["avisos"].append("La guia de TV ha fallat (%s)." % e)
        res["canals"] = canals
        oberts = [c for c in canals if EN_OBERT.search(c)]
        if oberts:
            return dict(res, estat="obert", avisos=["El fan en obert (%s): no hi ha cartell." % ", ".join(oberts)])
        if not canals:
            res["avisos"].append("No trobe el canal: COMPROVA si el fan en obert abans de publicar.")

    obrim = p["inici"] - timedelta(minutes=MINUTS_ABANS)
    res.update(dia_setmana=DIES[p["dia"].weekday()],
               data_text="%d %s%s" % (p["dia"].day, "d'" if MESOS[p["dia"].month - 1][0] in "ao" else "de ",
                                      MESOS[p["dia"].month - 1]),
               hora=p["inici"].strftime("%H:%M"), obrim=obrim.strftime("%H:%M"))

    dades = dissenys.partit(casa, escut(p["escut_casa"]), fora, escut(p["escut_fora"]), nom_comp, p["ronda"],
                            res["dia_setmana"], res["data_text"], res["hora"], res["obrim"])
    png = sortida / (res["data"] + ".png")
    dissenys.render(dissenys.disseny_final(dades), png)
    txt = sortida / (res["data"] + ".txt")
    txt.write_text(text_post(res), encoding="utf-8")
    return dict(res, estat="cartell", imatge=str(png), text=str(txt))


def main():
    a = argparse.ArgumentParser(description="Cartell del partit per a la penya")
    g = a.add_mutually_exclusive_group()
    g.add_argument("--data", type=date.fromisoformat, help="dia del partit, AAAA-MM-DD")
    g.add_argument("--proxim", action="store_true", help="el proxim partit")
    a.add_argument("--sortida", type=pathlib.Path, default=ACI / "cartells")
    a.add_argument("--calendari", type=pathlib.Path, help="pagina guardada del calendari (proves)")
    a.add_argument("--tv", type=pathlib.Path, help="pagina guardada de la guia de TV (proves)")
    args = a.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    sortida = args.sortida.resolve()
    sortida.mkdir(parents=True, exist_ok=True)

    llig = lambda fitxer, url: (fitxer.read_bytes() if fitxer else baixa(url)).decode("utf-8", "replace")
    avui = hora_madrid(datetime.now(timezone.utc)).date()
    try:
        partits = llig_calendari(llig(args.calendari, URL_CALENDARI))
        if args.proxim:
            p = next((x for x in partits if x["dia"] >= avui), None)
        else:
            dia = args.data or avui + timedelta(days=1)
            p = next((x for x in partits if x["dia"] == dia), None)
        if p is None:
            res = dict(estat="sense_partit", data=(args.data or avui + timedelta(days=1)).isoformat(), avisos=[])
        else:
            res = prepara(p, lambda: llig(args.tv, URL_TV), sortida)
    except Exception as e:
        res = dict(estat="error", data=(args.data or avui).isoformat(), avisos=["%s: %s" % (type(e).__name__, e)])

    cru = json.dumps(res, ensure_ascii=False, indent=2)
    if res["estat"] != "sense_partit":
        (sortida / (res["data"] + ".json")).write_text(cru, encoding="utf-8")
    print(cru)
    sys.exit(1 if res["estat"] == "error" else 0)


if __name__ == "__main__":
    main()
