# -*- coding: utf-8 -*-
"""Els quatre dissenys de cartell (1080x1080) de la Penya Barcelonista La Vilavella.
Cada funcio rep un dict amb les dades del partit i torna l'HTML.
    python dissenys.py            -> genera les propostes a propostes/
"""
import os, pathlib, subprocess, sys, tempfile
from PIL import Image

ACI = pathlib.Path(__file__).resolve().parent
REC = ACI / "recursos"
CHROMES = [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
           r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
           "/usr/bin/google-chrome"]
u = lambda r: (REC / r).as_uri()

BASE = """<!doctype html><meta charset=utf-8><style>
@font-face{font-family:Anton;src:url(%s)}
@font-face{font-family:BC;font-weight:600;src:url(%s)}
@font-face{font-family:BC;font-weight:700;src:url(%s)}
@font-face{font-family:BC;font-weight:800;src:url(%s)}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1080px;overflow:hidden}
body{position:relative;font-family:BC;font-weight:700;color:#fff;text-transform:uppercase}
.a{position:absolute}.an{font-family:Anton;font-weight:400}
.f{white-space:nowrap}img{display:block}
img.b{object-fit:contain;filter:drop-shadow(0 8px 16px rgba(0,0,0,.4))}
""" % tuple(u("fonts/" + f) for f in ("anton-400.woff2", "barlowc-600.woff2", "barlowc-700.woff2", "barlowc-800.woff2"))

# encongeix el text de cada .f fins que cap en data-w pixels
FIT = """<script>document.fonts.ready.then(()=>{document.querySelectorAll('.f').forEach(e=>{
let s=parseFloat(getComputedStyle(e).fontSize);const w=+e.dataset.w;
while(e.scrollWidth>w&&s>14){s-=1;e.style.fontSize=s+'px'}})})</script>"""

def copa(comp, color, h):
    """Copa dibuixada propia, una silueta per competicio."""
    c = comp.lower()
    if "champions" in c:      # orelles grans
        d = ("<path d='M34 12h52l-5 52c-2 22-10 32-21 34-11-2-19-12-21-34z'/>"
             "<path d='M34 18C6 4 2 44 40 70M86 18c28-14 32 26-6 52' fill='none' stroke='{c}' stroke-width='7'/>"
             "<path d='M55 96h10l4 24H51zM38 120h44v14H38z'/>")
    elif "supercopa" in c:    # calze ample
        d = ("<path d='M26 14h68l-8 26c-3 26-12 38-26 40-14-2-23-14-26-40z'/>"
             "<path d='M32 50c-20-4-20 18 4 18M88 50c20-4 20 18-4 18' fill='none' stroke='{c}' stroke-width='6'/>"
             "<path d='M54 80h12v16H54zM40 96h40v10H40zM32 108h56v26H32z'/>")
    elif "copa" in c:         # copa baixa amb peu alt
        d = ("<path d='M30 14h60v30c0 20-12 32-30 34-18-2-30-14-30-34z'/>"
             "<path d='M30 18H14v20c0 14 8 20 20 22M90 18h16v20c0 14-8 20-20 22' fill='none' stroke='{c}' stroke-width='6'/>"
             "<path d='M56 78h8l3 26H53zM42 104h36l6 30H36z'/>")
    else:                     # lliga
        d = ("<path d='M32 12h56l-6 48c-2 18-10 28-22 30-12-2-20-12-22-30z'/>"
             "<path d='M34 24H12c0 28 8 40 32 44M86 24h22c0 28-8 40-32 44' fill='none' stroke='{c}' stroke-width='7'/>"
             "<path d='M53 88h14l3 18H50zM36 106h48v28H36z'/>")
    return "<svg height='%d' viewBox='0 0 120 138' fill='%s'>%s</svg>" % (h, color, d.replace("{c}", color))

def disseny_a(p):
    return BASE + """
body{background:linear-gradient(115deg,#d3123f 0%%,#b00b3f 45%%,#7c0b3d 100%%)}
.bar{height:128px;background:linear-gradient(90deg,#0b1f5c,#143a8f);transform:skewX(-12deg);box-shadow:0 14px 30px rgba(0,0,0,.3);border-bottom:7px solid #f7c325}
.nom{font-size:78px;line-height:1.2;transform:skewX(-8deg)}
</style>
<svg class=a width=1080 height=1080 style="left:0;top:0"><g fill="#0b1f5c" opacity=".34"><path d="M760 0h120L560 1080H440z"/><path d="M980 0h120L780 1080H660z"/></g>
<path d="M0 0h1080v176L0 236z" fill="#0b1f5c"/><path d="M0 236l1080-60v10L0 246z" fill="#f7c325"/></svg>
<div class="a an f" data-w=980 style="left:50px;top:22px;font-size:150px;line-height:1.15;transform:skewX(-8deg);transform-origin:0 100%%">Vine a la penya!</div>
<div class="a bar" style="left:-40px;top:286px;width:690px"></div>
<div class="a bar" style="left:400px;top:440px;width:740px"></div>
<img class="a b" src="%(ec)s" style="left:40px;top:290px;width:118px;height:118px">
<div class="a an nom f" data-w=430 style="left:184px;top:302px">%(casa)s</div>
<div class="a an nom f" data-w=410 style="left:500px;top:456px;width:410px;text-align:right">%(fora)s</div>
<img class="a b" src="%(ef)s" style="left:932px;top:444px;width:118px;height:118px">
<div class="a an" style="left:268px;top:436px;font-size:92px;line-height:1.3;color:#f7c325;transform:skewX(-10deg)">VS</div>
<div class=a style="left:50px;top:624px">%(copa)s</div>
<div class="a an f" data-w=360 style="left:190px;top:622px;font-size:62px;line-height:1.15">%(comp)s</div>
<div class="a f" data-w=360 style="left:190px;top:698px;font-size:38px;line-height:1.1">%(ronda)s</div>
<div class="a an f" data-w=520 style="left:50px;top:778px;font-size:60px;line-height:1.2">%(dia)s</div>
<div class="a an" style="left:50px;top:842px;font-size:124px;line-height:1.1;color:#f7c325">%(hora)s</div>
<div class="a" style="left:0;top:988px;width:1080px;height:92px;background:#0b1f5c"></div>
<div class="a f" data-w=600 style="left:50px;top:1006px;font-size:48px;line-height:1.15;font-weight:800">Obrim la seu a les <span style="color:#f7c325">%(obrim)s</span></div>
<div class="a an" style="right:46px;top:1002px;font-size:42px;line-height:1.4">Força Barça!</div>
<img class="a b" src="%(penya)s" style="left:585px;top:582px;width:470px;height:398px">
""" % p + FIT

def disseny_b(p):
    return BASE + """
body{background:#0c2a78}
.n{font-size:66px;line-height:1.2;width:460px;text-align:center}
</style>
<svg class=a width=1080 height=1080 style="left:0;top:0"><defs><radialGradient id=g1 cx=".5" cy=".5" r=".5"><stop offset=0 stop-color="#ff4a6e" stop-opacity=".75"/><stop offset=1 stop-color="#ff4a6e" stop-opacity=0 /></radialGradient>
<radialGradient id=g2 cx=".5" cy=".5" r=".5"><stop offset=0 stop-color="#4b8bff" stop-opacity=".7"/><stop offset=1 stop-color="#4b8bff" stop-opacity=0 /></radialGradient></defs>
<path d="M0 0h650L430 1080H0z" fill="#a50044"/><circle cx=270 cy=410 r=330 fill="url(#g1)"/><circle cx=810 cy=410 r=330 fill="url(#g2)"/>
<path d="M644 0h12L436 1080h-12z" fill="#fff"/><path d="M0 0h1080v168H0z" fill="#08163f"/><path d="M0 700h1080v380H0z" fill="#08163f"/><path d="M0 700h1080v8H0z" fill="#f7c325"/></svg>
<img class="a" src="%(penya0)s" style="left:36px;top:14px;width:150px;height:142px;object-fit:contain">
<div class="a an f" data-w=830 style="left:210px;top:2px;font-size:98px;line-height:1.18">Vine a la penya!</div>
<div class="a f" data-w=830 style="left:212px;top:112px;font-size:36px;line-height:1.15;letter-spacing:.045em;color:#f7c325">Penya Barcelonista La Vilavella</div>
<div class="a f" data-w=900 style="left:50%%;transform:translateX(-50%%);top:192px;background:#f7c325;color:#08163f;font-weight:800;font-size:40px;line-height:1.1;padding:8px 28px 10px">%(comp)s · %(ronda)s</div>
<img class="a b" src="%(ec)s" style="left:125px;top:282px;width:290px;height:290px">
<img class="a b" src="%(ef)s" style="left:665px;top:282px;width:290px;height:290px">
<div class="a an" style="left:470px;top:352px;width:140px;height:140px;border-radius:50%%;background:#fff;color:#08163f;font-size:66px;line-height:136px;text-align:center">VS</div>
<div class="a an n" style="left:40px;top:592px"><span class=f data-w=440 style="display:inline-block;max-width:440px">%(casa)s</span></div>
<div class="a an n" style="left:580px;top:592px"><span class=f data-w=440 style="display:inline-block;max-width:440px">%(fora)s</span></div>
<div class="a an" style="left:44px;top:706px;font-size:216px;line-height:1.2">%(hh)s</div>
<div class="a an f" data-w=470 style="left:570px;top:738px;font-size:88px;line-height:1.15">%(ds)s</div>
<div class="a an f" data-w=470 style="left:570px;top:844px;font-size:70px;line-height:1.15;color:#f7c325">%(dm)s</div>
<div class="a" style="left:0;top:972px;width:1080px;height:108px;background:#f7c325"></div>
<div class="a f" data-w=640 style="left:44px;top:990px;font-size:58px;line-height:1.15;color:#08163f;font-weight:800">Obrim la seu a les %(obrim)s</div>
<div class="a an" style="right:44px;top:990px;font-size:46px;line-height:1.45;color:#a50044">Força Barça!</div>
""" % dict(p, penya0=u("escut.png"), hh=p["hora"].replace(" h", "")) + FIT

def disseny_c(p):
    return BASE + """
body{background:repeating-linear-gradient(90deg,#a50044 0 135px,#123a94 135px 270px);color:#14204a}
.c{left:50%%;transform:translateX(-50%%);text-align:center}
.t{width:270px;text-align:center;font-size:46px;line-height:1.15}
</style>
<div class=a style="inset:0;background:linear-gradient(180deg,rgba(0,0,0,.28),rgba(0,0,0,0) 30%%,rgba(0,0,0,.35))"></div>
<svg class=a width=1080 height=1080 style="left:0;top:0;filter:drop-shadow(0 20px 34px rgba(0,0,0,.45))"><path fill="#fbf4e2" d="M118 236h844a22 22 0 0 1 22 22v412a32 32 0 0 0 0 64v298a22 22 0 0 1-22 22H118a22 22 0 0 1-22-22V734a32 32 0 0 0 0-64V258a22 22 0 0 1 22-22z"/><path d="M146 702h788" stroke="#a50044" stroke-width=5 stroke-dasharray="4 16" stroke-linecap=round /></svg>
<div class="a an f" data-w=700 style="left:330px;top:38px;font-size:122px;line-height:1.2;color:#fff;text-shadow:0 5px 0 rgba(0,0,0,.25)">Vine a la penya!</div>
<img class="a b" src="%(penya0)s" style="left:40px;top:22px;width:272px;height:270px">
<div class="a c f" data-w=600 style="left:624px;top:262px;font-size:42px;line-height:1.2;color:#a50044;font-weight:800">%(comp)s · %(ronda)s</div>
<img class="a b" src="%(ec)s" style="left:168px;top:328px;width:240px;height:240px">
<img class="a b" src="%(ef)s" style="left:672px;top:328px;width:240px;height:240px">
<img class="a b" src="%(trofeu)s" style="left:435px;top:316px;width:210px;height:262px">
<div class="a an c" style="top:598px;font-size:56px;line-height:1.3;color:#a50044">VS</div>
<div class="a an" style="left:108px;top:582px;width:360px;text-align:center;font-size:70px;line-height:1.3"><span class=f data-w=332 style="display:inline-block;max-width:332px">%(casa)s</span></div>
<div class="a an" style="left:612px;top:582px;width:360px;text-align:center;font-size:70px;line-height:1.3"><span class=f data-w=332 style="display:inline-block;max-width:332px">%(fora)s</span></div>
<div class="a an f" data-w=440 style="left:150px;top:724px;font-size:66px;line-height:1.2">%(ds)s</div>
<div class="a an f" data-w=440 style="left:150px;top:802px;font-size:58px;line-height:1.2;color:#a50044">%(dm)s</div>
<div class="a an" style="right:150px;top:708px;font-size:148px;line-height:1.2">%(hh)s</div>
<div class="a" style="left:96px;top:884px;width:888px;height:170px;border-radius:0 0 22px 22px;overflow:hidden;background:#14204a">
<img class=a src="%(facana)s" style="left:0;top:0;width:372px;height:170px;object-fit:cover"><div class=a style="left:372px;top:0;width:6px;height:170px;background:#ffd23f"></div>
<div class="a f" data-w=460 style="left:404px;top:12px;font-size:52px;line-height:1.15;font-weight:800;color:#fff">Obrim la seu a les</div>
<div class="a an" style="left:404px;top:60px;font-size:78px;line-height:1.3;color:#ffd23f">%(obrim)s</div>
<div class="a an" style="right:24px;top:96px;font-size:37px;line-height:1.3;color:#fff">Força Barça!</div></div>
""" % dict(p, facana=u("facana.jpg"), penya0=u("escut.png"), hh=p["hora"].replace(" h", "")) + FIT

ESTIL_C = """
body{background:repeating-linear-gradient(90deg,#a50044 0 135px,#123a94 135px 270px);color:#14204a}
.c{left:50%;transform:translateX(-50%);text-align:center}
.eq{width:360px;text-align:center;line-height:1.3}.eq span{display:inline-block;max-width:332px}
</style>
<div class=a style="inset:0;background:linear-gradient(180deg,rgba(0,0,0,.28),rgba(0,0,0,0) 30%,rgba(0,0,0,.35))"></div>
"""

def disseny_c_ampla(p):
    """C amb la facana a tot l'ample, damunt de la franja d'obertura."""
    return BASE + ESTIL_C + """
<div class=a style="left:96px;top:190px;width:888px;height:868px;border-radius:22px;background:#fbf4e2;box-shadow:0 20px 34px rgba(0,0,0,.45);overflow:hidden">
<img class=a src="%(foto)s" style="left:0;top:462px;width:888px;height:332px;object-fit:cover">
<div class=a style="left:0;top:458px;width:888px;height:6px;background:#a50044"></div>
<div class=a style="left:0;top:794px;width:888px;height:74px;background:#14204a;border-top:6px solid #ffd23f"></div></div>
<div class="a an f" data-w=720 style="left:316px;top:14px;font-size:118px;line-height:1.2;color:#fff;text-shadow:0 5px 0 rgba(0,0,0,.25)">Vine a la penya!</div>
<img class="a b" src="%(penya0)s" style="left:44px;top:12px;width:244px;height:240px">
<div class="a c f" data-w=640 style="left:624px;top:206px;font-size:40px;line-height:1.2;color:#a50044;font-weight:800">%(comp)s · %(ronda)s</div>
<img class="a b" src="%(ec)s" style="left:193px;top:264px;width:190px;height:190px">
<img class="a b" src="%(ef)s" style="left:697px;top:264px;width:190px;height:190px">
<img class="a b" src="%(trofeu)s" style="left:440px;top:256px;width:200px;height:206px">
<div class="a an eq" style="left:108px;top:456px;font-size:60px"><span class=f data-w=332>%(casa)s</span></div>
<div class="a an eq" style="left:612px;top:456px;font-size:60px"><span class=f data-w=332>%(fora)s</span></div>
<div class="a an c" style="top:466px;font-size:48px;line-height:1.3;color:#a50044">VS</div>
<div class="a an f" data-w=560 style="left:126px;top:553px;font-size:62px;line-height:1.3">%(ds)s <span style="color:#a50044">%(dm)s</span></div>
<div class="a an" style="right:126px;top:532px;font-size:92px;line-height:1.25">%(hh)s</div>
<div class="a f c" data-w=840 style="top:995px;font-size:48px;line-height:1.2;font-weight:800;color:#fff">Obrim la seu a les <span style="color:#ffd23f">%(obrim)s</span> · Força Barça!</div>
""" % dict(p, foto=u("facana_ampla.jpg"), penya0=u("escut.png"), hh=p["hora"].replace(" h", "")) + FIT

def disseny_c_costat(p):
    """C amb la facana sencera a l'esquerra i les dades a la dreta."""
    return BASE + ESTIL_C + """
<div class=a style="left:96px;top:212px;width:888px;height:846px;border-radius:22px;background:#fbf4e2;box-shadow:0 20px 34px rgba(0,0,0,.45);overflow:hidden">
<img class=a src="%(foto)s" style="left:0;top:464px;width:510px;height:382px;object-fit:cover">
<div class=a style="left:0;top:458px;width:888px;height:6px;background:#a50044"></div>
<div class=a style="left:510px;top:690px;width:378px;height:156px;background:#14204a;border-top:6px solid #ffd23f"></div></div>
<div class="a an f" data-w=700 style="left:330px;top:2px;font-size:122px;line-height:1.2;color:#fff;text-shadow:0 5px 0 rgba(0,0,0,.25)">Vine a la penya!</div>
<div class="a an" style="right:52px;top:142px;font-size:44px;line-height:1.3;color:#ffd23f">Força Barça!</div>
<img class="a b" src="%(penya0)s" style="left:40px;top:14px;width:262px;height:260px">
<div class="a c f" data-w=640 style="left:634px;top:232px;font-size:40px;line-height:1.2;color:#a50044;font-weight:800">%(comp)s · %(ronda)s</div>
<img class="a b" src="%(ec)s" style="left:178px;top:290px;width:220px;height:220px;object-position:center">
<img class="a b" src="%(ef)s" style="left:682px;top:290px;width:220px;height:220px">
<img class="a b" src="%(trofeu)s" style="left:436px;top:284px;width:208px;height:240px">
<div class="a an eq" style="left:108px;top:546px;font-size:66px"><span class=f data-w=332>%(casa)s</span></div>
<div class="a an eq" style="left:612px;top:546px;font-size:66px"><span class=f data-w=332>%(fora)s</span></div>
<div class="a an c" style="top:558px;font-size:52px;line-height:1.3;color:#a50044">VS</div>
<div class="a an f" data-w=330 style="left:632px;top:690px;font-size:46px;line-height:1.3">%(ds)s <span style="color:#a50044">%(dm)s</span></div>
<div class="a an" style="left:632px;top:742px;font-size:122px;line-height:1.25">%(hh)s</div>
<div class="a f" data-w=330 style="left:632px;top:920px;font-size:43px;line-height:1.15;font-weight:800;color:#fff">Obrim la seu a les</div>
<div class="a an" style="left:632px;top:958px;font-size:66px;line-height:1.3;color:#ffd23f">%(obrim)s</div>
""" % dict(p, foto=u("facana_sencera.jpg"), penya0=u("escut.png"), hh=p["hora"].replace(" h", "")) + FIT

def disseny_final(p):
    """EL TRIAT PER L'ALEX (29-12-2026): entrada de partit, trofeu al centre i facana sencera baix."""
    return BASE + ESTIL_C + """
<svg class=a width=1080 height=1080 style="left:0;top:0;filter:drop-shadow(0 20px 34px rgba(0,0,0,.45))"><path fill="#fbf4e2" d="M118 208h844a22 22 0 0 1 22 22v388a32 32 0 0 0 0 64v358a22 22 0 0 1-22 22H118a22 22 0 0 1-22-22V682a32 32 0 0 0 0-64V230a22 22 0 0 1 22-22z"/><path d="M146 650h788" stroke="#a50044" stroke-width=5 stroke-dasharray="4 16" stroke-linecap=round /></svg>
<div class="a an f" data-w=700 style="left:330px;top:0;font-size:122px;line-height:1.2;color:#fff;text-shadow:0 5px 0 rgba(0,0,0,.25)">Vine a la penya!</div>
<div class="a an" style="right:52px;top:139px;font-size:44px;line-height:1.3;color:#ffd23f">Força Barça!</div>
<img class="a b" src="%(penya0)s" style="left:40px;top:22px;width:250px;height:246px;transform:rotate(-10deg)">
<div class="a c f" data-w=640 style="left:634px;top:228px;font-size:42px;line-height:1.2;color:#a50044;font-weight:800">%(comp)s · %(ronda)s</div>
<img class="a b" src="%(ec)s" style="left:171px;top:290px;width:234px;height:234px">
<img class="a b" src="%(ef)s" style="left:675px;top:290px;width:234px;height:234px">
<img class="a b" src="%(trofeu)s" style="left:436px;top:282px;width:208px;height:252px">
<div class="a an eq" style="left:108px;top:532px;font-size:68px"><span class=f data-w=332>%(casa)s</span></div>
<div class="a an eq" style="left:612px;top:532px;font-size:68px"><span class=f data-w=332>%(fora)s</span></div>
<div class="a an c" style="top:547px;font-size:54px;line-height:1.3;color:#a50044">VS</div>
<div class="a an f" data-w=400 style="left:150px;top:665px;font-size:64px;line-height:1.2">%(ds)s</div>
<div class="a an f" data-w=400 style="left:150px;top:739px;font-size:56px;line-height:1.2;color:#a50044">%(dm)s</div>
<div class="a an" style="right:140px;top:657px;font-size:130px;line-height:1.2">%(hora)s</div>
<div class="a" style="left:96px;top:820px;width:888px;height:242px;border-radius:0 0 22px 22px;overflow:hidden;background:#14204a">
<img class=a src="%(foto)s" style="left:0;top:0;width:323px;height:242px;object-fit:cover"><div class=a style="left:323px;top:0;width:6px;height:242px;background:#ffd23f"></div>
<div class="a f" data-w=500 style="left:358px;top:20px;font-size:66px;line-height:1.15;font-weight:800;color:#fff">Obrim la seu a les</div>
<div class="a an" style="left:358px;top:86px;font-size:108px;line-height:1.3;color:#ffd23f">%(obrim)s</div></div>
""" % dict(p, foto=u("facana_sencera.jpg"), penya0=u("escut.png")) + FIT

def disseny_d(p):
    return BASE + """
body{background:radial-gradient(900px 620px at 50%% 40%%,#1c3f9b 0%%,#0b1c55 52%%,#050c28 100%%)}
.o{color:#f0c766}.k{font-size:37px;line-height:1.05;letter-spacing:.06em;color:#c9d3f2;font-weight:600}
.col{top:828px;width:320px;text-align:center}
.n{width:400px;text-align:center;font-size:60px;line-height:1.3}
</style>
<svg class=a width=1080 height=1080 style="left:0;top:0"><defs>
<linearGradient id=l1 x1=0 y1=0 x2=.7 y2=1><stop offset=0 stop-color="#fff" stop-opacity=".5"/><stop offset=.85 stop-color="#fff" stop-opacity=0 /></linearGradient>
<linearGradient id=l2 x1=1 y1=0 x2=.3 y2=1><stop offset=0 stop-color="#fff" stop-opacity=".5"/><stop offset=.85 stop-color="#fff" stop-opacity=0 /></linearGradient>
<linearGradient id=ps x1=0 y1=0 x2=0 y2=1><stop offset=0 stop-color="#a50044" stop-opacity=0 /><stop offset=1 stop-color="#a50044" stop-opacity=".9"/></linearGradient></defs>
<path d="M0 0L300 760H740z" fill="url(#l1)"/><path d="M1080 0L780 760H340z" fill="url(#l2)"/>
<path d="M0 640h1080v440H0z" fill="url(#ps)"/>
<g fill="#fff"><circle cx=22 cy=22 r=9 /><circle cx=54 cy=22 r=9 /><circle cx=22 cy=54 r=9 /><circle cx=54 cy=54 r=9 /><circle cx=1058 cy=22 r=9 /><circle cx=1026 cy=22 r=9 /><circle cx=1058 cy=54 r=9 /><circle cx=1026 cy=54 r=9 /></g>
<path d="M60 806h960M60 962h960" stroke="#f0c766" stroke-width=3 /><path d="M380 830v108M700 830v108" stroke="#f0c766" stroke-width=2 opacity=".6"/></svg>
<img class="a b" src="%(penya0)s" style="left:425px;top:20px;width:230px;height:226px">
<div class="a an" style="left:0;top:246px;width:1080px;text-align:center;font-size:122px;line-height:1.2">Vine a la penya!</div>
<div class="a o" style="left:0;top:398px;width:1080px;display:flex;justify-content:center;align-items:center;gap:20px;font-size:44px;line-height:1.1;font-weight:700;letter-spacing:.04em">%(copa_d)s<span class=f data-w=820>%(comp)s · %(ronda)s</span></div>
<img class="a b" src="%(ec)s" style="left:180px;top:480px;width:220px;height:220px">
<img class="a b" src="%(ef)s" style="left:680px;top:480px;width:220px;height:220px">
<div class="a an o" style="left:0;width:1080px;top:534px;text-align:center;font-size:76px;line-height:1.3">VS</div>
<div class="a an n" style="left:90px;top:712px"><span class=f data-w=390 style="display:inline-block;max-width:390px">%(casa)s</span></div>
<div class="a an n" style="left:590px;top:712px"><span class=f data-w=390 style="display:inline-block;max-width:390px">%(fora)s</span></div>
<div class="a col" style="left:60px"><div class=k>%(ds)s</div><div class="an" style="font-size:66px;line-height:1.3"><span class=f data-w=268 style="display:inline-block;max-width:268px">%(dm)s</span></div></div>
<div class="a col" style="left:380px"><div class=k>Partit</div><div class="an o" style="font-size:78px;line-height:1.15">%(hh)s</div></div>
<div class="a col" style="left:700px"><div class=k>Obrim la seu</div><div class="an" style="font-size:78px;line-height:1.15">%(obrim0)s</div></div>
<div class="a an" style="left:0;top:976px;width:1080px;text-align:center;font-size:58px;line-height:1.3">Força Barça!</div>
""" % dict(p, penya0=u("escut.png"), hh=p["hora"].replace(" h", ""), obrim0=p["obrim"].replace(" h", ""),
           copa_d=copa(p["comp"], "#f0c766", 62)) + FIT

DISSENYS = {"A_evolucio": disseny_a, "B_cara_a_cara": disseny_b, "C_franges": disseny_c, "D_nit_de_partit": disseny_d}

def trofeu(comp):
    """Foto retallada del trofeu (recursos/copes), segons la competicio."""
    c = comp.lower()
    n = "champions" if "champions" in c else "supercopa" if "supercopa" in c else "copa" if "copa" in c else "lliga"
    return u("copes/%s.png" % n)

def partit(casa, ec, fora, ef, comp, ronda, ds, dm, hora, obrim):
    return dict(casa=casa, ec=u("escuts/%s.png" % ec), fora=fora, ef=u("escuts/%s.png" % ef), comp=comp, ronda=ronda,
                ds=ds, dm=dm, dia=ds + " " + dm, hora=hora + " h", obrim=obrim + " h",
                copa=copa(comp, "#f7c325", 128), trofeu=trofeu(comp), penya=u("escut_lletres_blanques.png"))

def render(html, desti):
    t = pathlib.Path(tempfile.mkdtemp()) / "c.html"; t.write_text(html, encoding="utf-8")
    ch = next((c for c in CHROMES if os.path.exists(c)), None) or sys.exit("No trobe Chrome")
    subprocess.run([ch, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
                    "--force-device-scale-factor=1", *([] if os.name == "nt" else ["--no-sandbox"]), "--window-size=1080,1080", "--virtual-time-budget=5000",
                    "--screenshot=" + str(pathlib.Path(desti).resolve()), t.as_uri()], capture_output=True)
    assert Image.open(desti).size == (1080, 1080)

if __name__ == "__main__":
    prova = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else None
    real = partit("Espanyol", "ESP", "Barça", "BCN", "Lliga", "Jornada 18", "Dissabte", "2 de gener", "21:00", "20:45")
    llarg = partit("Barça", "BCN", "Atlético de Madrid", "ATM", "Champions League", "Quarts de final", "Dimecres", "28 de setembre", "18:45", "18:30")
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as ex:
        list(ex.map(lambda t: render(*t), [(f(real), ACI / "propostes" / (n + ".png")) for n, f in DISSENYS.items()]
             + ([(f(llarg), prova / ("llarg_" + n + ".png")) for n, f in DISSENYS.items()] if prova else [])))
