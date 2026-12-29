# -*- coding: utf-8 -*-
"""
El que fa el nuvol cada dia: decidir si cal avisar l'Alex.

    python avisa.py vesprada              el partit de dema
    python avisa.py mati                  el partit d'hui (l'hora ha canviat?)
    python avisa.py prova --data AAAA-MM-DD    avisa sempre i no apunta res

Si cal avisar escriu avis.md i posa avisar=true i titol=... a GITHUB_OUTPUT.
No publica res: l'avis es per a que l'Alex decidisca.
"""

import argparse
import json
import os
import pathlib
import sys
from datetime import date, datetime, timedelta, timezone

sys.dont_write_bytecode = True
import cartell  # noqa: E402
from PIL import Image  # noqa: E402

ACI = pathlib.Path(__file__).resolve().parent
PARTITS = ACI / "docs" / "p"


def apunt(res):
    """El que ha de canviar perque valga la pena tornar a avisar."""
    return [res.get(k, "") for k in ("estat", "casa", "fora", "hora")]


def genera(dia, args):
    llig = lambda fitxer, url: (fitxer.read_bytes() if fitxer else cartell.baixa(url)).decode("utf-8", "replace")
    try:
        partits = cartell.llig_calendari(llig(args.calendari, cartell.URL_CALENDARI))
        p = next((x for x in partits if x["dia"] == dia), None)
        if p is None:
            return dict(estat="sense_partit", data=dia.isoformat(), avisos=[])
        return cartell.prepara(p, lambda: llig(args.tv, cartell.URL_TV), PARTITS)
    except Exception as e:
        return dict(estat="error", data=dia.isoformat(), avisos=["%s: %s" % (type(e).__name__, e)])


def missatge(mode, res, abans, web, usuari):
    """(titol, cos) de l'avis."""
    data = date.fromisoformat(res["data"])
    quan = "%d/%d" % (data.day, data.month)
    partit = "%s – %s" % (res.get("casa", "?"), res.get("fora", "?"))
    estat = res["estat"]
    canvi = bool(abans) and abans != apunt(res)

    if estat == "cartell":
        titol = "⚽ Cartell llest: %s · %s %s h" % (partit, quan, res["hora"])
        if canvi:
            titol = "❗ HA CANVIAT: %s · %s ara a les %s h" % (partit, quan, res["hora"])
    elif estat == "obert":
        titol = "📺 En obert, sense cartell: %s · %s" % (partit, quan)
    elif estat == "sense_hora":
        titol = "⏳ Hora per confirmar: %s · %s" % (partit, quan)
    elif estat == "sense_partit":
        titol = "❗ El partit del %s ja no està al calendari eixe dia" % quan
    elif estat == "desconeguda":
        titol = "❓ Competició desconeguda: %s · %s" % (partit, quan)
    else:
        titol = "⚠️ El generador ha fallat (%s)" % quan
    if mode == "prova":
        titol = "PROVA · " + titol

    cos = ["<!-- data:%s -->" % res["data"]] if estat == "cartell" else []
    cos += ["@%s" % usuari, ""] if usuari else []
    cos += ["> ⚠️ " + a for a in res["avisos"]] + [""]
    if estat == "cartell":
        pagina = "%s/?d=%s" % (web, res["data"])
        cos += ["### 👉 [Obrir al mòbil per a compartir](%s)" % pagina, "",
                "![cartell](%s/p/%s.png)" % (web, res["data"]), "",
                "Text de la publicació:", "", "```text",
                (PARTITS / (res["data"] + ".txt")).read_text(encoding="utf-8").strip(), "```", "",
                "No es publica res sol."]
        if mode == "prova" or os.environ.get("PUBLICAR") == "true":
            cos += ["**Per a publicar-lo a Facebook i Instagram, respon `publica`** "
                    "(val contestant este correu). Si no respons, no ix."]
        else:
            cos += ["Compartix-lo tu a les 20:00 si et pareix bé."]
    elif estat == "error":
        cos += ["Mira el calendari a mà i, si hi ha partit, fes el cartell des del PC."]
    return titol, "\n".join(cos) + "\n"


def main():
    a = argparse.ArgumentParser()
    a.add_argument("mode", choices=["vesprada", "mati", "prova"])
    a.add_argument("--data", type=date.fromisoformat)
    a.add_argument("--calendari", type=pathlib.Path)
    a.add_argument("--tv", type=pathlib.Path)
    args = a.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    PARTITS.mkdir(parents=True, exist_ok=True)

    avui = cartell.hora_madrid(datetime.now(timezone.utc)).date()
    dia = args.data or (avui + timedelta(days=1) if args.mode == "vesprada" else avui)
    apuntat = PARTITS / (dia.isoformat() + ".avisat.json")
    abans = json.loads(apuntat.read_text(encoding="utf-8")) if apuntat.exists() else None

    res = genera(dia, args)
    if res["estat"] == "cartell":        # Instagram nomes admet JPEG
        Image.open(res["imatge"]).convert("RGB").save(PARTITS / (res["data"] + ".jpg"), quality=95)
    if args.mode == "prova":
        cal = True
    elif res["estat"] == "sense_partit":
        cal = bool(abans) and abans[0] != "sense_partit"
    else:
        cal = abans != apunt(res)

    print(json.dumps(res, ensure_ascii=False, indent=2))
    print("avisar:", cal)
    eixida = ["avisar=%s" % str(cal).lower()]
    if cal:
        repo = os.environ.get("GITHUB_REPOSITORY", "usuari/repositori")
        usuari, nom = repo.split("/")
        titol, cos = missatge(args.mode, res, abans, "https://%s.github.io/%s" % (usuari, nom), usuari)
        (ACI / "avis.md").write_text(cos, encoding="utf-8")
        eixida.append("titol=" + titol)
        print(titol)
        if res["estat"] == "cartell":
            (PARTITS / "ultim.txt").write_text(res["data"], encoding="utf-8")
        if args.mode != "prova" and res["estat"] != "error":
            apuntat.write_text(json.dumps(apunt(res), ensure_ascii=False), encoding="utf-8")
    (PARTITS / (res["data"] + ".json")).unlink(missing_ok=True)
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write("\n".join(eixida) + "\n")


if __name__ == "__main__":
    main()
