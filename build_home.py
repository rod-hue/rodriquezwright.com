#!/usr/bin/env python3
"""Builds index.html: "Issue No. II", an editorial magazine design.

Content (photos, films, captions, links) is read from _src/home_v1.html so
nothing real is lost; this script only changes the design around it.
Run:  python3 build_home.py
"""
import re, html
from bs4 import BeautifulSoup

SRC = '_src/home_v1.html'
raw = open(SRC).read()
S = BeautifulSoup(raw, 'html.parser')
e = html.escape

# ---------- head (meta + JSON-LD kept from v1) ----------
head = raw[:raw.find('<style>')]
head = head.replace('<meta name="theme-color" content="#0a0a0b">', '<meta name="theme-color" content="#eee8dc">')
head = re.sub(r'<link href="https://fonts.googleapis.com/css2[^"]*" rel="stylesheet">',
  '<link href="https://fonts.googleapis.com/css2?family=Archivo:ital,wdth,wght@0,62..125,400..800;1,62..125,400..800&family=Bodoni+Moda:ital,opsz,wght@0,6..96,400..900;1,6..96,400..900&display=swap" rel="stylesheet">', head)
head = head.replace('<link rel="preload" as="image" href="img/hero.jpg">', '<link rel="preload" as="image" href="img/hero.jpg">')

def attrs(tag, keep=('width','height','style','src','alt','loading')):
    return ' '.join(f'{k}="{e(str(tag.get(k)))}"' for k in keep if tag.get(k) is not None)

# ---------- extract content ----------
room = []
for f in S.select('#roomGrid figure'):
    cls = [c for c in f.get('class', []) if c in ('tall', 'wide')]
    room.append((cls[0] if cls else '', f.img, f.figcaption.b.get_text(), f.figcaption.span.get_text()))
room_names = S.select_one('.room-names .track span').get_text(' ', strip=True)
room_names = [n.strip() for n in room_names.split('/') if n.strip()]
room_names = list(dict.fromkeys(room_names))

lens = [(f.img, f.figcaption.get_text()) for f in S.select('.lens-card')]
wall = []
for t in S.select('#wall .tile'):
    v = t.video
    wall.append(dict(yt=t['data-yt'], img=t.img, vsrc=v['data-src'], vstyle=v.get('style', ''),
                     cat=t.select_one('.cap span').get_text(), title=t.select_one('.cap b').get_text(),
                     size=[c for c in t['class'] if c in ('big', 'wide')]))
arc_rows = [r.select('.arc-card') for r in S.select('.arc-row')]
cbc_grid = S.select_one('#cbc .cbc-grid')
dcc = S.select_one('#dc-chamber')
dcc_grid = dcc.select_one('.cbc-grid')
dcc_copy = dcc.select_one('.dcc-copy')
gallery = S.select('#gallery img')
slides = []
for s in S.select('.slide'):
    meta = [x.get_text() for x in s.select('.slide-meta span')]
    slides.append(dict(yt=s['data-yt'], poster=s.select_one('img.poster'), vsrc=s.video['data-src'],
                       vstyle=s.video.get('style', ''), title=' '.join(x.get_text() for x in s.select('.slide-title span')),
                       views=meta[1] if len(meta) > 1 else '', dur=meta[2] if len(meta) > 2 else '',
                       latest='Latest single' in meta))
tt_cards = S.select('.tt-card')
tt_foot = S.select_one('.tt-foot')
press = [(a['href'], a.select_one('.src').get_text(), a.select_one('.t').get_text(), a.select_one('.dt').get_text())
         for a in S.select('.press-list a')]
svc = [(li.select_one('.n').get_text(), li.select_one('.t').get_text(), li.select_one('.d').get_text(),
        li.a['data-s'], li.a.get('data-peek', '')) for li in S.select('#svc li')]
timeline = []
for c in S.select('.tl-card'):
    figs = [(d.b.get_text(), d.small.get_text()) for d in c.select('.fig > div')]
    timeline.append((c.select_one('.yr').get_text(), c.h3.get_text(), (c.p.get_text() if c.p else ''), figs))
campaigns = [x.get_text() for x in S.select('.marquee .track span:not(.d)') if not x.get('aria-hidden')]

# ---------- render helpers ----------
def room_html():
    out = []
    for i, (size, img, b, sp) in enumerate(room, 1):
        out.append(f'<figure class="cs {size}" data-frame="{i:02d}"><div class="cs-img"><img {attrs(img)}></div>'
                   f'<figcaption><span class="fr">RW&#8239;{i:02d}A</span><b>{e(b)}</b><i>{e(sp)}</i></figcaption></figure>')
    return ''.join(out)

def wall_html():
    out = []
    for w in wall:
        size = ' '.join(w['size'])
        out.append(f'<button class="film {size}" data-yt="{w["yt"]}" aria-label="Play {e(w["title"])}">'
                   f'<img {attrs(w["img"])}><video style="{w["vstyle"]}" muted loop playsinline preload="none" data-src="{w["vsrc"]}" aria-hidden="true"></video>'
                   f'<span class="film-cap"><span class="k">{e(w["cat"])}</span><b>{e(w["title"])}</b></span><span class="film-play" aria-hidden="true"></span></button>')
    return ''.join(out)

def arc_html(row):
    cards = []
    for a in row:
        cards.append(f'<a class="arc" href="{e(a["href"])}" target="_blank" rel="noopener"><img {attrs(a.img)}>'
                     f'<span><b>{e(a.b.get_text())}</b><i>{e(a.i.get_text())}</i></span></a>')
    s = ''.join(cards)
    return f'<div class="arc-row"><div class="arc-track">{s}<span class="arc-dup" aria-hidden="true">{s}</span></div></div>'

def films_html():
    out = []
    for i, s in enumerate(slides, 2):
        out.append(f'<button class="reel-card" data-yt="{s["yt"]}" aria-label="Watch {e(s["title"])}">'
                   f'<span class="rc-media"><img {attrs(s["poster"])}><video style="{s["vstyle"]}" muted loop playsinline preload="none" data-src="{s["vsrc"]}" aria-hidden="true"></video></span>'
                   f'<span class="rc-meta"><span>No. {i:02d}</span><span>{e(s["views"])}</span><span>{e(s["dur"])}</span>{"<span class=red>Latest single</span>" if s["latest"] else ""}</span>'
                   f'<span class="rc-title">{e(s["title"])}</span></button>')
    return ''.join(out)

def gallery_html():
    cols = [[], [], [], []]
    for i, g in enumerate(gallery):
        cols[i % 4].append(f'<img {attrs(g)}>')
    return ''.join(f'<div class="gcol" data-speed="{sp}">{"".join(c)}</div>' for c, sp in zip(cols, (-6, 8, -10, 5)))

def tt_html():
    out = []
    for li in tt_cards:
        a = li.a
        out.append(f'<li><a class="tok" href="{e(a["href"])}" target="_blank" rel="noopener"><img {attrs(a.img)}>'
                   f'<span class="tok-meta"><span class="k">{e(a.select_one(".tok-meta .mono, .tt-meta .gold").get_text())}</span>'
                   f'<b>{e(a.select_one(".tt-meta b").get_text())}</b><span>{e(a.select(".tt-meta .mono")[-1].get_text())}</span></span></a></li>')
    return ''.join(out)

def timeline_html():
    out = []
    for yr, h3, p, figs in timeline:
        f = ''.join(f'<div><b>{e(a)}</b><small>{e(b)}</small></div>' for a, b in figs)
        out.append(f'<li class="rec"><span class="rec-yr">{e(yr)}</span><div class="rec-body"><h3>{e(h3)}</h3>'
                   f'{"<p>"+e(p)+"</p>" if p else ""}{"<div class=rec-figs>"+f+"</div>" if f else ""}</div></li>')
    return ''.join(out)

def svc_html():
    out = []
    for n, t, d, s, peek in svc:
        out.append(f'<li><a href="#letters" data-u="rod" data-d="leooperations.com" data-s="{s}" data-peek="{peek}">'
                   f'<span class="n">{e(n)}</span><span class="t">{e(t)}</span><span class="d">{e(d)}</span><span class="ar" aria-hidden="true">&rarr;</span></a></li>')
    return ''.join(out)

def press_html():
    return ''.join(f'<li><a href="{e(h)}" target="_blank" rel="noopener"><span class="src">{e(s)}</span><span class="t">{e(t)}</span><span class="dt">{e(d)}</span></a></li>'
                   for h, s, t, d in press)

def strip_cls(node):
    """Reuse CBC / Chamber grids but drop old utility classes."""
    s = str(node)
    return s.replace('class="cbc-grid dcc-grid"', 'class="dgrid dcc"').replace('class="cbc-grid"', 'class="dgrid"')

BARCODE = ''.join(f'<rect x="{x}" y="0" width="{w}" height="40"/>' for x, w in
                  [(0,2),(4,1),(7,3),(12,1),(15,2),(19,1),(22,1),(25,3),(30,2),(34,1),(37,2),(41,3),(46,1),(49,2),(53,1),(56,3),(61,1),(64,2),(68,1),(71,2),(75,3),(80,1),(83,2),(87,1),(90,3)])

CSS = r"""
:root{
  --paper:#eee8dc; --paper2:#e4dccb; --card:#f6f2e9; --ink:#15130f; --ink2:#38332c; --muted:#6c6457;
  --rule:rgba(21,19,15,.18); --red:#c2351c; --red2:#e0583c;
  --night:#0f0e0c; --night2:#1a1815; --cream:#f2ece0; --cream2:#bdb4a3; --nrule:rgba(242,236,224,.16);
  --serif:"Bodoni Moda","Didot","Bodoni 72",Georgia,serif; --sans:"Archivo",system-ui,sans-serif;
  --pad:clamp(16px,4vw,64px); --ease:cubic-bezier(.16,1,.3,1);
  color-scheme:light;
}
*{box-sizing:border-box;margin:0;padding:0}
html{background:var(--paper);overflow-x:clip;scroll-behavior:smooth}
body{background:var(--paper);color:var(--ink);font:400 17px/1.62 var(--sans);font-stretch:100%;-webkit-font-smoothing:antialiased;overflow-x:clip}
a{color:inherit;text-decoration:none}
img,video{display:block;max-width:100%}
img{height:auto}
button{font:inherit;color:inherit;background:none;border:0;cursor:pointer;text-align:left}
::selection{background:var(--red);color:#fff}
:focus-visible{outline:2px solid var(--red);outline-offset:3px}
.k{font:600 11px/1.2 var(--sans);font-stretch:75%;letter-spacing:.18em;text-transform:uppercase}
.red{color:var(--red)}
.skip{position:absolute;left:-999px;top:8px;background:var(--ink);color:var(--paper);padding:8px 12px;z-index:200}.skip:focus{left:8px}

/* paper grain */
body::before{content:"";position:fixed;inset:0;pointer-events:none;z-index:90;opacity:.35;mix-blend-mode:multiply;
 background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='220' height='220'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='2' stitchTiles='stitch'/%3E%3CfeColorMatrix values='0 0 0 0 .08 0 0 0 0 .07 0 0 0 0 .05 0 0 0 .09 0'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")}

/* running head */
.rh{position:fixed;top:0;left:0;right:0;z-index:80;display:grid;grid-template-columns:1fr auto 1fr;align-items:center;gap:16px;
 padding:12px var(--pad);background:var(--paper);border-bottom:1px solid var(--rule);transition:transform .45s var(--ease)}
.rh.hide{transform:translateY(-100%)}
.rh .mono{font-family:var(--serif);font-style:italic;font-weight:600;font-size:22px;letter-spacing:-.01em;line-height:1}
.rh .mono i{color:var(--red);font-style:normal;font-weight:800}
.rh nav{display:flex;gap:22px;justify-content:center}
.rh nav a{font:600 12px/1 var(--sans);font-stretch:80%;letter-spacing:.14em;text-transform:uppercase;color:var(--ink2);position:relative;padding:6px 0}
.rh nav a::after{content:"";position:absolute;left:0;right:0;bottom:0;height:1px;background:var(--red);transform:scaleX(0);transform-origin:left;transition:transform .25s var(--ease)}
.rh nav a:hover::after{transform:scaleX(1)}
.rh .cta{justify-self:end;font:700 12px/1 var(--sans);font-stretch:80%;letter-spacing:.14em;text-transform:uppercase;background:var(--red);color:#fff;padding:10px 14px}
.rh .cta:hover{background:var(--ink)}
.prog{position:absolute;left:0;bottom:-1px;height:2px;width:100%;background:var(--red);transform-origin:0 50%;transform:scaleX(0)}
@media (max-width:980px){.rh nav{display:none}.rh{grid-template-columns:1fr auto}}

/* ===== COVER SPREAD ===== */
.spread{min-height:100svh;padding:calc(64px + 3vh) var(--pad) 5vh;display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);gap:clamp(24px,3.4vw,64px);align-items:center}
.toc,.side{align-self:stretch;display:flex;flex-direction:column;justify-content:center}
.toc h2,.side h2{font:600 11px/1 var(--sans);font-stretch:75%;letter-spacing:.2em;text-transform:uppercase;color:var(--red);padding-bottom:12px;border-bottom:2px solid var(--ink)}
.toc ol{list-style:none}
.toc li a{display:grid;grid-template-columns:42px minmax(0,1fr);gap:4px 12px;padding:14px 0;border-bottom:1px solid var(--rule);transition:padding .3s var(--ease)}
.toc li a:hover{padding-left:8px}
.toc .pg{grid-row:span 2;font:italic 400 30px/1 var(--serif);color:var(--red)}
.toc b{font:700 19px/1.1 var(--serif);letter-spacing:-.01em}
.toc i{font-style:normal;font-size:13px;color:var(--muted);line-height:1.35}
.side .st{padding:14px 0;border-bottom:1px solid var(--rule)}
.side .st b{display:block;font:400 clamp(40px,4.2vw,62px)/.95 var(--serif);letter-spacing:-.03em;font-variant-numeric:lining-nums}
.side .st b sup{font-size:.45em;color:var(--red);vertical-align:.9em;margin-left:2px}
.side .st span{display:block;font-size:13px;color:var(--muted);margin-top:6px;line-height:1.35}
.side .sig{margin-top:18px;font:italic 400 15px/1.45 var(--serif);color:var(--ink2)}

.cover-wrap{perspective:1600px;justify-self:center}
.cover{position:relative;height:min(84svh,1040px);aspect-ratio:3/4;container-type:inline-size;background:var(--night);color:#fff;overflow:hidden;
 box-shadow:0 1px 0 rgba(0,0,0,.08),0 30px 60px -20px rgba(21,19,15,.45),0 60px 120px -40px rgba(21,19,15,.35);transform-style:preserve-3d;will-change:transform}
.cover-media{position:absolute;left:0;right:0;top:7%;height:100%;overflow:hidden}
.cover-media img,.cover-media video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 0}
.cover-media video{opacity:0;transition:opacity 1.2s ease}.cover-media video.on{opacity:1}
.cover::after{content:"";position:absolute;inset:0;pointer-events:none;background:
 linear-gradient(180deg,rgba(15,14,12,.0) 0%,rgba(15,14,12,0) 55%,rgba(15,14,12,.78) 100%),
 linear-gradient(180deg,rgba(15,14,12,.55) 0%,rgba(15,14,12,0) 22%)}
.cover::before{content:"";position:absolute;inset:0;z-index:5;pointer-events:none;background:linear-gradient(105deg,rgba(255,255,255,0) 40%,rgba(255,255,255,.10) 50%,rgba(255,255,255,0) 60%);transform:translateX(-120%)}
.cover.shine::before{animation:shine 1.8s var(--ease) .2s 1 forwards}
@keyframes shine{to{transform:translateX(120%)}}
.cv-top{position:absolute;z-index:3;top:2.4%;left:4.5%;right:4.5%;display:flex;justify-content:space-between;font:600 2.3cqw/1 var(--sans);font-stretch:75%;letter-spacing:.2em;text-transform:uppercase;color:rgba(255,255,255,.82)}
.mast{position:absolute;z-index:3;top:5.2%;left:0;right:0;text-align:center;line-height:.8;color:#fff}
.mast .first{display:block;font:600 3.2cqw/1 var(--sans);font-stretch:75%;letter-spacing:.62em;text-transform:uppercase;margin:0 0 1.2cqw .62em}
.mast .word{display:inline-block;font-family:var(--serif);font-weight:900;font-size:24cqw;font-kerning:normal;letter-spacing:-.035em;font-variation-settings:"opsz" 96}
.mast .word span{display:inline-block}
.mast .ii{display:inline-block;font:italic 400 8.5cqw/1 var(--serif);color:var(--red2);vertical-align:top;margin-left:.4cqw;transform:translateY(2.2cqw)}
.mast .row{white-space:nowrap}
.cl-r{position:absolute;z-index:3;right:4.5%;top:41%;width:30%;list-style:none;text-align:right}
.cl-r li{text-shadow:0 1px 12px rgba(0,0,0,.6);padding:2cqw 0;border-top:1px solid rgba(255,255,255,.35);font:500 2.6cqw/1.25 var(--sans);color:rgba(255,255,255,.88)}
.cl-r li b{display:block;font:800 4.3cqw/1 var(--sans);font-stretch:68%;text-transform:uppercase;letter-spacing:.02em;color:#fff}
.cl-l{position:absolute;z-index:3;left:4.5%;bottom:5%;width:62%}
.cl-l .tag{display:inline-block;background:var(--red);color:#fff;font:700 2.3cqw/1 var(--sans);font-stretch:75%;letter-spacing:.18em;text-transform:uppercase;padding:1.2cqw 1.6cqw;margin-bottom:2cqw}
.cl-l .big{font:900 7.1cqw/.95 var(--sans);font-stretch:62%;text-transform:uppercase;letter-spacing:-.005em}
.cl-l .big em{font:italic 500 7.4cqw/.9 var(--serif);text-transform:none;letter-spacing:-.02em;color:#ffd9cf}
.cl-l .sm{margin-top:2.2cqw;font:500 2.7cqw/1.35 var(--sans);color:rgba(255,255,255,.84);max-width:92%}
.bc{position:absolute;z-index:3;right:4.5%;bottom:5%;background:#fff;color:#111;padding:1.4cqw 1.6cqw 1cqw;text-align:center}
.bc svg{width:16cqw;height:auto;display:block;fill:#111}
.bc span{display:block;font:600 1.7cqw/1 var(--sans);letter-spacing:.12em;margin-top:.8cqw}

@media (max-width:1180px){
 .spread{grid-template-columns:1fr 1fr;grid-template-areas:"cover cover" "toc side";padding-top:84px}
 .cover-wrap{grid-area:cover;width:100%;display:flex;justify-content:center}.toc{grid-area:toc}.side{grid-area:side}
 .cover{height:auto;width:min(620px,100%)}
}
@media (max-width:640px){
 .spread{grid-template-columns:minmax(0,1fr);grid-template-areas:"cover" "toc" "side";padding:68px 0 40px;gap:28px}
 .toc,.side{padding:0 var(--pad)}
 .cover{width:100vw;box-shadow:none}
 .cover-wrap{width:100%}
}

/* ===== shared feature system ===== */
.feature{position:relative;padding:clamp(72px,11vh,140px) var(--pad)}
.folio{display:flex;justify-content:space-between;gap:16px;padding-bottom:12px;border-bottom:1px solid var(--rule);margin-bottom:clamp(36px,6vh,72px);color:var(--muted)}
.folio .k:first-child{color:var(--red)}
.night .folio{border-color:var(--nrule);color:var(--cream2)}
.folio .k:first-child{white-space:nowrap}
@media (max-width:640px){.folio .k:last-child{display:none}.spread .side{display:none}}
.night{background:var(--night);color:var(--cream)}
.night ::selection{background:var(--red2)}
.hed{font-family:var(--serif);font-weight:400;font-size:clamp(52px,9.2vw,152px);line-height:.9;letter-spacing:-.035em;font-variation-settings:"opsz" 96}
.hed em{font-style:italic;color:var(--red)}
.night .hed em{color:var(--red2)}
.dek{font:400 clamp(19px,1.7vw,24px)/1.45 var(--serif);color:var(--ink2);max-width:36ch}
.night .dek{color:var(--cream2)}
.drop::first-letter{float:left;font:italic 400 5.4em/.78 var(--serif);color:var(--red);margin:.06em .1em 0 0}
.btn{display:inline-flex;align-items:center;gap:12px;font:700 12px/1 var(--sans);font-stretch:80%;letter-spacing:.16em;text-transform:uppercase;padding:16px 20px;border:1.5px solid currentColor;transition:background .2s,color .2s}
.btn:hover{background:var(--ink);color:var(--paper);border-color:var(--ink)}
.night .btn:hover{background:var(--cream);color:var(--night);border-color:var(--cream)}
.btn .ar{transition:transform .25s var(--ease)}.btn:hover .ar{transform:translateX(4px)}

/* editor's letter */
.letter{display:grid;grid-template-columns:minmax(0,3fr) minmax(0,9fr);gap:clamp(24px,4vw,64px)}
.letter .k{color:var(--red)}
.letter p{font:400 clamp(28px,3.9vw,60px)/1.12 var(--serif);letter-spacing:-.02em;font-variation-settings:"opsz" 72}
.letter p mark{background:none;color:var(--red);font-style:italic;background-image:linear-gradient(var(--red),var(--red));background-size:0% 2px;background-repeat:no-repeat;background-position:0 92%;transition:background-size 1.4s var(--ease)}
.letter p mark.on{background-size:100% 2px}
.letter .by{margin-top:28px;font:italic 400 18px/1.4 var(--serif);color:var(--muted)}
@media (max-width:760px){.letter{grid-template-columns:1fr}}

/* the ledger */
.ledger{list-style:none;border-top:2px solid var(--ink)}
.ledger li{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,6fr) minmax(0,4fr);gap:24px;align-items:baseline;padding:clamp(18px,3vh,32px) 0;border-bottom:1px solid var(--rule)}
.ledger .num{font:400 clamp(60px,9vw,150px)/.85 var(--serif);letter-spacing:-.04em;font-variant-numeric:lining-nums tabular-nums}
.ledger .num sup{font-size:.4em;color:var(--red);vertical-align:1.1em}
.ledger .lbl{font:500 clamp(18px,1.6vw,23px)/1.3 var(--sans)}
.ledger .src{font:600 11px/1.5 var(--sans);font-stretch:75%;letter-spacing:.14em;text-transform:uppercase;color:var(--muted)}
@media (max-width:760px){.ledger li{grid-template-columns:1fr;gap:6px}}

/* contact sheet */
.sheet-top{display:grid;grid-template-columns:minmax(0,7fr) minmax(0,5fr);gap:32px;align-items:end;margin-bottom:clamp(32px,5vh,56px)}
.sheet{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));grid-auto-rows:clamp(120px,13vw,220px);grid-auto-flow:dense;gap:10px;background:#000;padding:10px;border:1px solid var(--nrule)}
.cs{position:relative;grid-column:span 2;grid-row:span 1;overflow:hidden;background:#000}
.cs.tall{grid-row:span 2}.cs.wide{grid-column:span 4;grid-row:span 2}
.cs-img{position:absolute;inset:0}
.cs img{width:100%;height:100%;object-fit:cover;filter:grayscale(.15) contrast(1.05);transition:transform .9s var(--ease),filter .5s}
.cs:hover img{transform:scale(1.05);filter:none}
.cs figcaption{position:absolute;left:0;right:0;bottom:0;padding:28px 12px 10px;background:linear-gradient(0deg,rgba(0,0,0,.82),rgba(0,0,0,0));display:flex;flex-direction:column;gap:2px}
.cs .fr{position:absolute;top:8px;left:10px;font:600 10px/1 var(--sans);font-stretch:75%;letter-spacing:.2em;color:#ff8a70}
.cs figcaption b{font:700 15px/1.15 var(--serif)}
.cs figcaption i{font-style:normal;font-size:12px;color:var(--cream2)}
.cs::after{content:"";position:absolute;inset:8px;border:2px solid var(--red2);border-radius:46% 54% 50% 50%/52% 48% 52% 48%;opacity:0;transform:scale(1.08) rotate(-3deg);transition:opacity .3s,transform .5s var(--ease);pointer-events:none}
.cs:hover::after{opacity:.9;transform:scale(1) rotate(-1deg)}
.names{margin-top:28px;overflow:hidden;white-space:nowrap;border-top:1px solid var(--nrule);border-bottom:1px solid var(--nrule);padding:14px 0}
.names .track{display:inline-flex;gap:28px;animation:mq 60s linear infinite;font:italic 400 clamp(22px,2.4vw,34px)/1 var(--serif)}
.names .track span:nth-child(even){color:var(--red2)}
@keyframes mq{to{transform:translateX(-50%)}}
.sheet-foot{display:flex;justify-content:space-between;align-items:center;gap:16px;margin-top:28px;flex-wrap:wrap;color:var(--cream2)}
@media (max-width:760px){.sheet-top{grid-template-columns:1fr}.sheet{grid-template-columns:repeat(2,minmax(0,1fr));grid-auto-rows:44vw}.cs.wide{grid-column:span 2}.cs{grid-column:span 1}}

/* strategist */
.strat{display:grid;grid-template-columns:minmax(0,6fr) minmax(0,5fr);gap:clamp(28px,5vw,80px);align-items:start;margin-top:clamp(32px,5vh,56px)}
.strat figure img{width:100%;aspect-ratio:4/5;object-fit:cover}
.strat figcaption{margin-top:10px;font:italic 400 15px/1.4 var(--serif);color:var(--muted)}
.cols p{margin-bottom:1.05em;max-width:62ch}
.cols p.lead{font:400 clamp(22px,2vw,28px)/1.3 var(--serif)}
.cols strong{font-weight:700}
.pull{margin:28px 0;padding:22px 0;border-top:2px solid var(--ink);border-bottom:1px solid var(--rule);font:italic 400 clamp(28px,3vw,44px)/1.1 var(--serif);color:var(--red);letter-spacing:-.02em}
.credits{margin-top:clamp(48px,8vh,96px);border-top:2px solid var(--ink);padding-top:14px}
.credits .k{color:var(--red)}
.credits ul{list-style:none;columns:4 180px;column-gap:24px;margin-top:16px}
.credits li{font:700 clamp(18px,1.6vw,22px)/1.2 var(--serif);padding:8px 0;border-bottom:1px solid var(--rule);break-inside:avoid}
@media (max-width:860px){.strat{grid-template-columns:1fr}}

/* the record */
.record{list-style:none;border-top:2px solid var(--ink)}
.rec{display:grid;grid-template-columns:minmax(110px,2fr) minmax(0,7fr);gap:24px;padding:24px 0;border-bottom:1px solid var(--rule)}
.rec-yr{font:italic 400 clamp(40px,5vw,72px)/.9 var(--serif);color:var(--red);letter-spacing:-.03em}
.rec h3{font:700 clamp(21px,2vw,28px)/1.2 var(--serif);letter-spacing:-.01em}
.rec p{margin-top:6px;color:var(--ink2);max-width:60ch}
.rec-figs{display:flex;gap:32px;margin-top:12px;flex-wrap:wrap}
.rec-figs b{display:block;font:400 34px/1 var(--serif)}
.rec-figs small{font:600 11px/1 var(--sans);font-stretch:75%;letter-spacing:.16em;text-transform:uppercase;color:var(--muted)}
.record-end{padding:28px 0;font:italic 400 clamp(26px,3vw,40px)/1.2 var(--serif)}
.record-end em{color:var(--red)}

/* studio (night) */
.lens{display:flex;gap:12px;overflow-x:auto;scroll-snap-type:x mandatory;scroll-padding-left:var(--pad);padding-bottom:12px;margin:clamp(32px,5vh,56px) calc(var(--pad)*-1) 0;padding-left:var(--pad);padding-right:var(--pad);scrollbar-width:thin}
.lens figure{flex:0 0 clamp(240px,30vw,420px);scroll-snap-align:start}
.lens img{width:100%;aspect-ratio:3/2;object-fit:cover}
.lens figcaption{margin-top:8px;font:500 13px/1.3 var(--sans);color:var(--cream2)}
.films-head{display:flex;justify-content:space-between;align-items:end;gap:16px;margin:clamp(56px,9vh,110px) 0 20px;border-bottom:1px solid var(--nrule);padding-bottom:12px}
.films-head h3{font:400 clamp(34px,4vw,58px)/1 var(--serif);letter-spacing:-.03em}
.films-head h3 em{color:var(--red2)}
.films-head a{font:600 12px/1 var(--sans);font-stretch:80%;letter-spacing:.14em;text-transform:uppercase;color:var(--cream2)}
.films-head a:hover{color:#fff}
.films{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));grid-auto-rows:clamp(150px,13vw,230px);grid-auto-flow:dense;gap:12px}
.film{position:relative;overflow:hidden;background:#000;display:block}
.film.big{grid-column:span 2;grid-row:span 2}.film.wide{grid-column:span 2}
.film img,.film video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.film video{opacity:0;transition:opacity .4s}.film.playing video{opacity:1}
.film img{transition:transform .9s var(--ease)}.film:hover img{transform:scale(1.04)}
.film::after{content:"";position:absolute;inset:0;background:linear-gradient(0deg,rgba(0,0,0,.8),rgba(0,0,0,0) 55%)}
.film-cap{position:absolute;z-index:2;left:14px;right:14px;bottom:12px;display:flex;flex-direction:column;gap:4px}
.film-cap .k{color:#ff8a70}
.film-cap b{font:700 clamp(15px,1.3vw,20px)/1.15 var(--serif)}
.film-play{position:absolute;z-index:2;top:12px;right:12px;width:38px;height:38px;border-radius:50%;background:var(--red);opacity:0;transform:scale(.7);transition:.3s var(--ease)}
.film-play::after{content:"";position:absolute;left:15px;top:12px;border-left:11px solid #fff;border-top:7px solid transparent;border-bottom:7px solid transparent}
.film:hover .film-play,.film:focus-visible .film-play{opacity:1;transform:scale(1)}
@media (max-width:860px){.films{grid-template-columns:repeat(2,minmax(0,1fr));grid-auto-rows:40vw}.film.big{grid-column:span 2;grid-row:span 1}}

/* archive */
.arc-top{display:grid;grid-template-columns:auto minmax(0,1fr);gap:clamp(24px,4vw,64px);align-items:end}
.arc-num{font:400 clamp(110px,19vw,320px)/.78 var(--serif);letter-spacing:-.06em;color:var(--ink)}
.arc-num sup{font-size:.35em;color:var(--red);vertical-align:1.1em}
.arc-rows{margin:clamp(40px,6vh,72px) calc(var(--pad)*-1) 0;display:flex;flex-direction:column;gap:12px}
.arc-row{overflow:hidden}
.arc-track{display:inline-flex;gap:12px;animation:mq 90s linear infinite}
.arc-row:nth-child(2) .arc-track{animation-direction:reverse;animation-duration:110s}
.arc-row:hover .arc-track{animation-play-state:paused}
.arc-dup{display:inline-flex;gap:12px}
.arc{position:relative;flex:0 0 auto;height:clamp(150px,17vw,250px);overflow:hidden;background:var(--paper2)}
.arc img{height:100%;width:auto;max-width:none;object-fit:cover;transition:transform .8s var(--ease)}
.arc:hover img{transform:scale(1.05)}
.arc span{position:absolute;left:0;right:0;bottom:0;padding:24px 10px 8px;background:linear-gradient(0deg,rgba(0,0,0,.8),rgba(0,0,0,0));color:#fff;display:flex;justify-content:space-between;gap:8px;font-size:12px}
.arc b{font:700 14px/1.2 var(--serif)}
.arc i{font-style:normal;color:#ffb09e}
@media (max-width:760px){.arc-top{grid-template-columns:1fr}}

/* dispatches */
.dispatch{margin-top:clamp(64px,10vh,120px)}
.dispatch-head{display:flex;justify-content:space-between;align-items:end;gap:16px;border-top:2px solid var(--ink);padding-top:14px;margin-bottom:20px;flex-wrap:wrap}
.dispatch-head h3{font:400 clamp(30px,3.6vw,52px)/1.02 var(--serif);letter-spacing:-.025em;max-width:22ch}
.dispatch-head h3 em{color:var(--red)}
.dgrid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));grid-auto-rows:clamp(140px,14vw,240px);grid-auto-flow:dense;gap:10px}
.dgrid figure{position:relative;overflow:hidden;background:var(--paper2)}
.dgrid figure.big{grid-column:span 2;grid-row:span 2}.dgrid figure.tall{grid-row:span 2}.dgrid figure.wide{grid-column:span 2}
.dgrid img,.dgrid video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.dgrid figcaption{position:absolute;left:0;right:0;bottom:0;padding:26px 12px 10px;background:linear-gradient(0deg,rgba(0,0,0,.8),rgba(0,0,0,0));color:#fff;display:flex;flex-direction:column;font-size:12px}
.dgrid figcaption b{font:700 16px/1.2 var(--serif)}
.dgrid.dcc{grid-template-columns:repeat(2,minmax(0,1fr));grid-auto-rows:clamp(220px,26vw,420px)}
.dcc-copy{margin-top:18px;max-width:70ch;color:var(--ink2)}
.dcc-copy a{border-bottom:1px solid var(--red)}
.arc-foot{display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap;margin-top:clamp(40px,6vh,64px)}
.tags{display:flex;flex-wrap:wrap;gap:8px}
.tags span{font:600 11px/1 var(--sans);font-stretch:75%;letter-spacing:.16em;text-transform:uppercase;border:1px solid var(--rule);padding:8px 10px}
@media (max-width:760px){.dgrid,.dgrid.dcc{grid-template-columns:repeat(2,minmax(0,1fr));grid-auto-rows:44vw}}

/* publisher */
.front{border:2px solid var(--ink);background:var(--card);padding:clamp(18px,3vw,40px);margin-top:clamp(32px,5vh,56px)}
.nameplate{display:flex;justify-content:space-between;align-items:center;gap:12px;border-bottom:4px double var(--ink);padding-bottom:12px;flex-wrap:wrap}
.nameplate b{font:900 clamp(30px,5vw,76px)/1 var(--serif);letter-spacing:-.03em}
.nameplate span{font:600 11px/1.4 var(--sans);font-stretch:75%;letter-spacing:.16em;text-transform:uppercase;color:var(--muted)}
.front-grid{display:grid;grid-template-columns:minmax(0,7fr) minmax(0,5fr);gap:clamp(24px,4vw,56px);margin-top:24px}
.front-hed{font:400 clamp(34px,4.6vw,72px)/1.02 var(--serif);letter-spacing:-.03em}
.front-hed em{color:var(--red)}
.beats{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0 24px}
.beats span{font:600 11px/1 var(--sans);font-stretch:75%;letter-spacing:.16em;text-transform:uppercase;background:var(--ink);color:var(--paper);padding:8px 10px}
@media (max-width:860px){.front-grid{grid-template-columns:1fr}}

/* artist (night) */
.artist{position:relative;overflow:hidden;padding-bottom:0}
.artist-grid{display:grid;grid-template-columns:minmax(0,6fr) minmax(0,5fr);gap:clamp(28px,5vw,80px);align-items:center}
.artist-word{font:900 clamp(96px,20vw,340px)/.78 var(--serif);letter-spacing:-.05em;color:transparent;-webkit-text-stroke:1.5px var(--cream);white-space:nowrap}
.artist-word i{font-style:italic;font-weight:400;color:var(--red2);-webkit-text-stroke:0}
.artist-photo{position:relative}
.artist-photo img{width:100%;aspect-ratio:2/3;object-fit:cover}
.tracks{list-style:none;counter-reset:t;border-top:1px solid var(--nrule);margin-top:28px}
.tracks li{counter-increment:t;display:grid;grid-template-columns:40px minmax(0,1fr) auto;gap:12px;align-items:baseline;padding:14px 0;border-bottom:1px solid var(--nrule)}
.tracks li::before{content:counter(t,decimal-leading-zero);font:italic 400 16px/1 var(--serif);color:var(--red2)}
.tracks b{font:700 clamp(20px,1.8vw,26px)/1.1 var(--serif)}
.tracks span{font:600 11px/1 var(--sans);font-stretch:75%;letter-spacing:.14em;text-transform:uppercase;color:var(--cream2)}
.listen{display:flex;flex-wrap:wrap;gap:8px;margin-top:22px}
.listen a{font:700 12px/1 var(--sans);font-stretch:80%;letter-spacing:.14em;text-transform:uppercase;border:1px solid var(--nrule);padding:12px 14px}
.listen a:hover{background:var(--cream);color:var(--night)}
@media (max-width:860px){.artist-grid{grid-template-columns:1fr}}

/* million */
.million{display:grid;grid-template-columns:minmax(0,7fr) minmax(0,5fr);gap:clamp(24px,4vw,64px);align-items:center;padding-top:clamp(64px,10vh,120px)}
.mil-frame{position:relative;display:block;width:100%;aspect-ratio:16/9;overflow:hidden;background:#000}
.mil-frame video{width:100%;height:100%;object-fit:cover}
.mil-frame .film-play{opacity:1;transform:none;width:64px;height:64px;top:50%;left:50%;right:auto;margin:-32px 0 0 -32px}
.mil-frame .film-play::after{left:25px;top:20px;border-left-width:18px;border-top-width:12px;border-bottom-width:12px}
.mil-num{font:400 clamp(64px,8.6vw,150px)/.85 var(--serif);letter-spacing:-.05em;font-variant-numeric:lining-nums tabular-nums}
.mil-txt{font:italic 400 clamp(22px,2vw,30px)/1.25 var(--serif);color:var(--cream2);margin-top:12px}
@media (max-width:860px){.million{grid-template-columns:1fr}}

/* reel */
.reel{display:flex;gap:16px;overflow-x:auto;scroll-snap-type:x mandatory;scroll-padding-left:var(--pad);margin:24px calc(var(--pad)*-1) 0;padding:0 var(--pad) 18px;scrollbar-width:thin}
.reel-card{flex:0 0 clamp(270px,34vw,520px);scroll-snap-align:start;display:block}
.rc-media{position:relative;display:block;aspect-ratio:16/9;overflow:hidden;background:#000}
.rc-media img,.rc-media video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.rc-media video{opacity:0;transition:opacity .4s}.reel-card.playing video{opacity:1}
.rc-meta{display:flex;gap:14px;margin-top:12px;font:600 11px/1 var(--sans);font-stretch:75%;letter-spacing:.16em;text-transform:uppercase;color:var(--cream2)}
.rc-meta .red{color:var(--red2)}
.rc-title{display:block;margin-top:8px;font:400 clamp(28px,3vw,44px)/1 var(--serif);letter-spacing:-.025em}
.reel-card:hover .rc-title{color:var(--red2)}

/* tiktok */
.tok-stats{display:flex;gap:clamp(24px,5vw,72px);margin:24px 0 28px;flex-wrap:wrap}
.tok-stats b{display:block;font:400 clamp(44px,5vw,80px)/.9 var(--serif);letter-spacing:-.03em}
.tok-stats span{font:600 11px/1 var(--sans);font-stretch:75%;letter-spacing:.16em;text-transform:uppercase;color:var(--cream2)}
.toks{list-style:none;display:flex;gap:12px;overflow-x:auto;scroll-snap-type:x mandatory;scroll-padding-left:var(--pad);margin:0 calc(var(--pad)*-1);padding:0 var(--pad) 16px;scrollbar-width:thin}
.toks li{flex:0 0 clamp(170px,17vw,240px);scroll-snap-align:start}
.tok{position:relative;display:block;aspect-ratio:9/16;overflow:hidden;background:#000}
.tok img{width:100%;height:100%;object-fit:cover;transition:transform .8s var(--ease)}
.tok:hover img{transform:scale(1.05)}
.tok-meta{position:absolute;left:0;right:0;bottom:0;padding:40px 10px 10px;background:linear-gradient(0deg,rgba(0,0,0,.85),rgba(0,0,0,0));display:flex;flex-direction:column;gap:3px;font-size:12px;color:var(--cream2)}
.tok-meta .k{color:#ff8a70}
.tok-meta b{font:700 15px/1.2 var(--serif);color:#fff}
.tok-foot{margin-top:16px;font-size:13px;color:var(--cream2)}
.tok-foot a{border-bottom:1px solid var(--red2);margin-left:8px;color:var(--cream)}

/* in frame */
.inframe{padding-bottom:0}
.inframe-box{position:relative;overflow:hidden;height:clamp(520px,95vh,980px);margin:clamp(28px,5vh,48px) calc(var(--pad)*-1) 0}
.inframe .gcols{position:absolute;inset:-12% var(--pad);display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}
.gcol{display:flex;flex-direction:column;gap:12px}
.gcol img{width:100%;aspect-ratio:2/3;object-fit:cover}

@media (max-width:760px){.inframe .gcols{grid-template-columns:repeat(2,minmax(0,1fr))}.gcol:nth-child(n+3){display:none}}

/* press */
.press{list-style:none;border-top:2px solid var(--ink)}
.press a{display:grid;grid-template-columns:minmax(140px,2fr) minmax(0,7fr) auto;gap:24px;align-items:baseline;padding:22px 0;border-bottom:1px solid var(--rule);transition:padding .3s var(--ease),color .2s}
.press a:hover{padding-left:12px;color:var(--red)}
.press .src{font:700 12px/1.3 var(--sans);font-stretch:80%;letter-spacing:.16em;text-transform:uppercase}
.press .t{font:italic 400 clamp(22px,2.4vw,34px)/1.15 var(--serif);letter-spacing:-.015em}
.press .dt{font:600 11px/1 var(--sans);font-stretch:75%;letter-spacing:.14em;text-transform:uppercase;color:var(--muted)}
@media (max-width:760px){.press a{grid-template-columns:1fr;gap:6px}}

/* hire */
.hire .hed{max-width:12ch}
.hire-intro{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:clamp(20px,4vw,56px);margin:clamp(28px,4vh,48px) 0}
.hire-intro p{font:400 clamp(18px,1.5vw,21px)/1.5 var(--sans);color:var(--ink2)}
.svc{list-style:none;border-top:2px solid var(--ink)}
.svc a{display:grid;grid-template-columns:56px minmax(0,4fr) minmax(0,5fr) 32px;gap:20px;align-items:center;padding:24px 0;border-bottom:1px solid var(--rule);transition:background .2s,padding .3s var(--ease)}
.svc a:hover{background:var(--ink);color:var(--paper);padding-left:14px;padding-right:14px}
.svc .n{font:italic 400 26px/1 var(--serif);color:var(--red)}
.svc .t{font:400 clamp(24px,2.6vw,40px)/1.05 var(--serif);letter-spacing:-.02em}
.svc .d{font-size:15px;color:var(--muted)}.svc a:hover .d{color:var(--cream2)}
.svc .ar{font-size:22px}
.peek{position:fixed;z-index:70;top:0;left:0;width:260px;aspect-ratio:4/3;pointer-events:none;opacity:0;transform:scale(.85);transition:opacity .25s,transform .35s var(--ease);overflow:hidden;box-shadow:0 30px 60px -20px rgba(0,0,0,.5)}
.peek.on{opacity:1;transform:scale(1)}
.peek img{width:100%;height:100%;object-fit:cover}
.cta-row{display:flex;align-items:center;justify-content:space-between;gap:24px;flex-wrap:wrap;margin-top:clamp(40px,6vh,72px)}
.cta-big{display:inline-flex;align-items:center;gap:16px;background:var(--red);color:#fff;font:400 clamp(28px,3.4vw,52px)/1 var(--serif);letter-spacing:-.02em;padding:clamp(18px,2vw,26px) clamp(24px,3vw,40px)}
.cta-big:hover{background:var(--ink)}
@media (max-width:760px){.hire-intro{grid-template-columns:1fr}.svc a{grid-template-columns:40px minmax(0,1fr) 24px}.svc .d{grid-column:2}.svc .ar{grid-row:1;grid-column:3}}
@media (hover:none){.peek{display:none}}

/* letters */
.letters{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:clamp(28px,5vw,80px);align-items:center}
.letters img{width:100%;aspect-ratio:2/3;object-fit:cover}
.mail{display:block;border-top:2px solid var(--ink);padding:18px 0 22px;margin-top:22px}
.mail .k{color:var(--red)}
.mail b{display:block;font:400 clamp(28px,3vw,44px)/1.05 var(--serif);letter-spacing:-.02em;margin:8px 0 4px}
.mail .em{font-size:15px;color:var(--muted)}
.mail:hover b{color:var(--red)}
.socials{display:flex;flex-wrap:wrap;gap:8px;margin-top:28px}
.socials a{font:700 12px/1 var(--sans);font-stretch:80%;letter-spacing:.14em;text-transform:uppercase;border:1px solid var(--rule);padding:12px 14px}
.socials a:hover{background:var(--ink);color:var(--paper)}
@media (max-width:860px){.letters{grid-template-columns:1fr}.letters figure{max-width:420px}}

/* footer */
.foot{background:var(--night);color:var(--cream);padding:clamp(56px,9vh,110px) var(--pad) 32px;overflow:hidden}
.foot-mast{padding-bottom:.2em;font:900 clamp(80px,24vw,420px)/.78 var(--serif);letter-spacing:-.05em;text-align:center;color:var(--cream)}
.foot-mast i{font-style:italic;font-weight:400;color:var(--red2);font-size:.4em;vertical-align:top}
.deep{display:flex;flex-wrap:wrap;justify-content:center;gap:10px 26px;margin:36px 0 28px;font:600 12px/1 var(--sans);font-stretch:80%;letter-spacing:.14em;text-transform:uppercase}
.deep a{color:var(--cream2)}.deep a:hover{color:#fff}
.colophon{display:flex;justify-content:space-between;flex-wrap:wrap;gap:12px;border-top:1px solid var(--nrule);padding-top:18px;font-size:13px;color:var(--cream2)}
.colophon a{color:var(--cream);border-bottom:1px solid var(--red2)}

/* lightbox */
.lb{position:fixed;inset:0;z-index:150;background:rgba(10,9,8,.92);display:none;align-items:center;justify-content:center;padding:var(--pad)}
.lb.open{display:flex}
.lb-frame{width:min(1200px,100%);aspect-ratio:16/9;background:#000}
.lb-frame iframe{width:100%;height:100%;border:0}
.lb-x{position:absolute;top:18px;right:18px;width:48px;height:48px;color:#fff;font-size:30px;line-height:1;text-align:center}
.lb-yt{position:absolute;bottom:18px;left:50%;transform:translateX(-50%);color:var(--cream2);font:600 12px/1 var(--sans);letter-spacing:.14em;text-transform:uppercase}

/* reveal (content is visible without JS; JS only adds motion) */
@media (prefers-reduced-motion: reduce){
 *,*::before,*::after{animation:none!important;transition:none!important}
 .cover-media video{display:none}
}
"""

def section_letter():
    m = S.select_one('#manifesto')
    txt = m.decode_contents().replace('<em>', '<mark>').replace('</em>', '</mark>')
    return f'''<section class="feature" id="letter" aria-label="From the editor">
  <div class="folio"><span class="k">p. 02</span><span class="k">From the editor</span><span class="k">Issue No. II</span></div>
  <div class="letter"><span class="k">The short version</span><div><p>{txt}</p><p class="by">The campaign operator, the photographer and the publisher are the same person. This issue is his.</p></div></div>
</section>'''

def section_ledger():
    rows = []
    for rc in S.select('.rc[data-receipt]'):
        n = rc.select_one('[data-count]')['data-count']
        num = rc.select_one('.num')
        suffix = ''.join(str(x) for x in num.contents[1:])
        suffix = suffix.replace('<sup>', '<sup>').strip()
        rows.append(f'<li><span class="num"><span data-count="{n}">{int(n):,}</span>{suffix}</span><span class="lbl">{e(rc.select_one(".lbl").get_text())}</span><span class="src">{e(rc.select_one(".receipt").get_text())}</span></li>')
    return f'''<section class="feature" id="ledger" aria-label="By the numbers">
  <div class="folio"><span class="k">p. 03</span><span class="k">The ledger</span><span class="k">Receipts, not adjectives</span></div>
  <h2 class="hed">Every claim comes with a <em>receipt.</em></h2>
  <p class="dek" style="margin:24px 0 clamp(32px,5vh,56px)">No adjectives, just the work. Each figure names where it comes from.</p>
  <ol class="ledger">{"".join(rows)}</ol>
</section>'''

def build():
    names = ''.join(f'<span>{e(n)}</span>' for n in room_names) * 2
    camp = ''.join(f'<li>{e(c)}</li>' for c in campaigns)
    lens_h = ''.join(f'<figure><img {attrs(i)}><figcaption>{e(c)}</figcaption></figure>' for i, c in lens)
    pub = S.select('.pub-copy p')
    artist_img = S.select_one('.artist-bg img')
    tracks = ''.join(f'<li><b>{e(li.select("span")[0].get_text())}</b><span>{e(li.select("span")[1].get_text())}</span></li>' for li in S.select('.tracks li'))
    listen = ''.join(str(a) for a in S.select('.listen a'))
    socials = ''.join(str(a) for a in S.select('.socials a'))
    portrait = S.select_one('.contact-img img')
    strat_img = S.select_one('#stratImg img')
    strat_p = S.select('.strat-copy p')
    tt_stats = ''.join(f'<div><b>{e(d.b.get_text())}</b><span>{e(d.span.get_text())}</span></div>' for d in S.select('.tt-stats > div'))

    body = f'''<a class="skip" href="#letter">Skip to content</a>
<header class="rh" id="rh">
  <a class="mono" href="#top" aria-label="Rodriquez Wright II, home">RW <i>II</i></a>
  <nav aria-label="Sections"><a href="#strategist">Strategist</a><a href="#studio">Studio</a><a href="#archive">Archive</a><a href="#publisher">Publisher</a><a href="#artist">Artist</a><a href="#press">Press</a></nav>
  <a class="cta" href="#hire">Work with me</a>
  <span class="prog" id="prog"></span>
</header>

<main id="top">
<section class="spread" aria-label="Cover">
  <aside class="toc" aria-label="In this issue">
    <h2>In this issue</h2>
    <ol>
      <li><a href="#strategist"><span class="pg">06</span><b>The Strategist</b><i>Fourteen years, 25 states, one firm</i></a></li>
      <li><a href="#studio"><span class="pg">10</span><b>The Studio</b><i>He doesn't just run the campaign. He films it.</i></a></li>
      <li><a href="#archive"><span class="pg">14</span><b>The Archive</b><i>1,000+ events, from swearing-ins to galas</i></a></li>
      <li><a href="#publisher"><span class="pg">20</span><b>The Publisher</b><i>Washington DC Magazine</i></a></li>
      <li><a href="#artist"><span class="pg">24</span><b>The Artist</b><i>Rod212 and Monday's million</i></a></li>
      <li><a href="#hire"><span class="pg">32</span><b>Now Booking</b><i>Websites, films, campaigns</i></a></li>
    </ol>
  </aside>

  <div class="cover-wrap">
    <article class="cover" id="cover">
      <div class="cover-media"><img width="1466" height="2200" src="img/hero.jpg" alt="Rodriquez Wright II seated on a bench in a dark art gallery, wearing a black tuxedo, chin resting on his fist" fetchpriority="high"><video class="hero-vid" muted loop playsinline preload="none" poster="img/hero.jpg" data-hero="img/hero-loop.mp4" aria-hidden="true" tabindex="-1"></video></div>
      <div class="cv-top"><span>Nashville / Washington</span><span>Issue No. II</span><span>Winter 2026</span></div>
      <h1 class="mast"><span class="first">Rodriquez</span><span class="row"><span class="word">Wright</span><span class="ii">II</span></span></h1>
      <ul class="cl-r" aria-label="Highlights">
        <li><b>Campaigns</b>650K doors knocked</li>
        <li><b>Media</b>1,000+ events shot</li>
        <li><b>Music</b>1M views on Monday</li>
      </ul>
      <div class="cl-l">
        <span class="tag">The cover story</span>
        <p class="big">The strategist Nashville voters <em>never see</em></p>
        <p class="sm">Plus: the publisher of Washington DC Magazine, and Rod212 on a million views.</p>
      </div>
      <div class="bc" aria-hidden="true"><svg viewBox="0 0 93 40">{BARCODE}</svg><span>RW 0212 II</span></div>
    </article>
  </div>

  <aside class="side" aria-label="By the numbers">
    <h2>By the numbers</h2>
    <div class="st"><b>650K<sup>+</sup></b><span>Doors knocked by field programs he built and led</span></div>
    <div class="st"><b>25</b><span>States of campaign, ballot and organizing work</span></div>
    <div class="st"><b>1,000<sup>+</sup></b><span>Events photographed, swearing-ins to galas</span></div>
    <div class="st"><b>1M</b><span>Views on one Rod212 music video</span></div>
    <p class="sig">Campaign strategist, magazine publisher, recording artist. Nashville, Tennessee.</p>
  </aside>
</section>

{section_letter()}
{section_ledger()}

<section class="feature night" id="room" aria-label="In the room">
  <div class="folio"><span class="k">p. 04</span><span class="k">Contact sheet</span><span class="k">Shot by Rodriquez Wright II</span></div>
  <div class="sheet-top">
    <h2 class="hed">In the <em>room.</em></h2>
    <p class="dek">From <b>Beyonc&eacute;</b> on stage to <b>the Met Gala</b> carpet, <b>the White House</b> to <b>TSU Homecoming with Jeezy</b>. When the moment matters, he is the one holding the camera.</p>
  </div>
  <div class="sheet">{room_html()}</div>
  <div class="names" aria-hidden="true"><div class="track">{names}</div></div>
  <div class="sheet-foot"><span class="k">361K followers on Instagram</span><a class="btn" href="https://www.instagram.com/rod212/" target="_blank" rel="noopener">See it all on Instagram <span class="ar">&rarr;</span></a></div>
</section>

<section class="feature" id="strategist">
  <div class="folio"><span class="k">p. 06</span><span class="k">Feature / The cover story</span><span class="k">Leo Operations</span></div>
  <h2 class="hed">The <em>Strategist.</em></h2>
  <div class="strat">
    <figure><img {attrs(strat_img)}><figcaption>Every empty seat is a voter someone still has to reach.</figcaption></figure>
    <div class="cols">
      <p class="lead drop">{strat_p[0].decode_contents()}</p>
      {''.join('<p>'+p.decode_contents()+'</p>' for p in strat_p[1:])}
      <p class="pull">Fourteen years, twenty-five states, and the doors to prove it.</p>
      <a class="btn" href="https://leooperations.com/">Visit Leo Operations <span class="ar">&rarr;</span></a>
    </div>
  </div>
  <div class="credits"><span class="k">Campaigns and leaders</span><ul>{camp}</ul></div>
</section>

<section class="feature" id="career" aria-label="Career" style="padding-top:0">
  <div class="folio"><span class="k">p. 08</span><span class="k">The record</span><span class="k">2012 to now</span></div>
  <h2 class="hed" style="margin-bottom:clamp(28px,5vh,56px)">Fourteen years, <em>in the field.</em></h2>
  <ol class="record">{timeline_html()}</ol>
  <p class="record-end">The next chapter is <em>yours to write.</em></p>
</section>

<section class="feature night" id="studio">
  <div class="folio"><span class="k">p. 10</span><span class="k">The screening room</span><span class="k">Leo Operations Studio</span></div>
  <h2 class="hed">The <em>Studio.</em></h2>
  <p class="dek" style="margin-top:22px">He doesn't just run the campaign. He films it. Campaign ads, endorsement spots, concerts, galas and brand films: more than 50 films and thousands of photos for candidates, artists, schools and companies.</p>
  <div class="lens">{lens_h}</div>
  <div class="films-head"><h3>Recent <em>work.</em></h3><a href="https://www.youtube.com/@leooperations" target="_blank" rel="noopener">All films on YouTube &rarr;</a></div>
  <div class="films">{wall_html()}</div>
</section>

<section class="feature" id="archive" aria-label="Photography archive">
  <div class="folio"><span class="k">p. 14</span><span class="k">The archive</span><span class="k">Rod Wright Photography</span></div>
  <div class="arc-top">
    <div class="arc-num"><span id="arcNum">1,000</span><sup>+</sup></div>
    <div><h2 class="hed" style="font-size:clamp(44px,6vw,96px)">Events photographed. <em>And counting.</em></h2>
    <p class="dek" style="margin-top:18px">Swearing-ins, campaign kickoffs, galas, courtrooms, homecomings and the State Capitol. When Nashville makes history, he is usually the one holding the camera.</p></div>
  </div>
  <div class="arc-rows">{''.join(arc_html(r) for r in arc_rows)}</div>

  <div class="dispatch" id="cbc">
    <div class="dispatch-head"><h3>Dispatch from Washington: the CBC Foundation <em>Phoenix Awards.</em></h3><span class="k">Annual Legislative Conference</span></div>
    {strip_cls(cbc_grid)}
  </div>
  <div class="dispatch" id="dc-chamber">
    <div class="dispatch-head"><h3>DC Chamber of Commerce <em>Chamber&rsquo;s Choice Gala.</em></h3><span class="k">Official media partner / Nov. 13, 2026</span></div>
    {strip_cls(dcc_grid)}
    {str(dcc_copy)}
  </div>
  <div class="arc-foot"><div class="tags"><span>Campaigns</span><span>Judiciary</span><span>Galas</span><span>HBCU</span><span>Nonprofits</span><span>Sports</span><span>Headshots</span></div>
  <a class="btn" href="https://rodwrightphotography.pixieset.com/" target="_blank" rel="noopener">Browse the galleries <span class="ar">&rarr;</span></a></div>
</section>

<section class="feature" id="publisher" style="padding-top:0">
  <div class="folio"><span class="k">p. 20</span><span class="k">The publisher</span><span class="k">Washington, D.C.</span></div>
  <h2 class="hed">The <em>Publisher.</em></h2>
  <div class="front">
    <div class="nameplate"><b>Washington DC Magazine</b><span>Politics / Culture / Sports / Community<br>Est. in the District</span></div>
    <div class="front-grid">
      <p class="front-hed">Covering Washington the way the people who live there <em>actually see it.</em></p>
      <div>
        {''.join('<p style="margin-bottom:1em">'+p.decode_contents()+'</p>' for p in pub)}
        <div class="beats"><span>D.C. Politics</span><span>Culture</span><span>Sports</span><span>Community</span><span>Interviews</span></div>
        <a class="btn" href="https://www.washingtondcmagazine.com/author/rod/">Read his work <span class="ar">&rarr;</span></a>
      </div>
    </div>
  </div>
</section>

<section class="feature night artist" id="artist" aria-label="Rod212">
  <div class="folio"><span class="k">p. 24</span><span class="k">Back of the book / The artist</span><span class="k">Rod212</span></div>
  <div class="artist-word" aria-hidden="true">ROD<i>212</i></div>
  <div class="artist-grid">
    <div class="artist-photo"><img {attrs(artist_img)}></div>
    <div>
      <h2 class="hed" style="font-size:clamp(44px,6vw,96px)">Same voice, <em>different stage.</em></h2>
      <ol class="tracks">{tracks}</ol>
      <div class="listen">{listen}</div>
    </div>
  </div>
  <div class="million" id="million">
    <button class="mil-frame" data-yt="jHpVxPPFTg8" aria-label="Watch Monday, the official video"><video style="object-position:39% 32%" muted loop playsinline preload="none" poster="media/monday.jpg" data-src="media/monday.mp4" aria-hidden="true"></video><span class="film-play" aria-hidden="true"></span></button>
    <div><span class="k" style="color:var(--red2)">Rod212 / &ldquo;Monday&rdquo; (Official Video)</span>
      <div class="mil-num"><span id="milNum">1,000,000</span></div>
      <p class="mil-txt">views on one music video. And counting.</p></div>
  </div>
  <div class="films-head" id="videos"><h3>Now <em>showing.</em></h3><span class="k" style="color:var(--cream2)">Official music videos</span></div>
  <div class="reel">{films_html()}</div>
  <div class="films-head" id="tiktok"><h3>Their <em>soundtrack.</em></h3><span class="k" style="color:var(--cream2)">Creators using Rod212 sounds</span></div>
  <p class="dek">Creators around the world have picked Rod212 songs to score their own videos: morning routines, recipes, haircuts, dance clips and game news.</p>
  <div class="tok-stats">{tt_stats}</div>
  <ul class="toks">{tt_html()}</ul>
  <p class="tok-foot">{tt_foot.decode_contents()}</p>
  <div style="height:clamp(64px,10vh,120px)"></div>
</section>

<section class="feature inframe" id="gallery" aria-label="Photo gallery">
  <div class="folio"><span class="k">p. 28</span><span class="k">Portfolio</span><span class="k">Nashville / Washington / New York</span></div>
  <h2 class="hed">In <em>frame.</em></h2>
  <div class="inframe-box"><div class="gcols">{gallery_html()}</div></div>
</section>

<section class="feature" id="press">
  <div class="folio"><span class="k">p. 30</span><span class="k">Clippings</span><span class="k">Selected coverage</span></div>
  <h2 class="hed" style="margin-bottom:clamp(28px,5vh,56px)">In the <em>press.</em></h2>
  <ul class="press">{press_html()}</ul>
</section>

<section class="feature hire" id="hire" style="padding-top:0">
  <div class="folio"><span class="k">p. 32</span><span class="k">Now booking 2027</span><span class="k">Work with me</span></div>
  <h2 class="hed">This site is the <em>pitch.</em></h2>
  <div class="hire-intro">
    <p>If it stopped you scrolling, imagine what it can do for your brand, your campaign or your music. <strong>Leo Operations</strong> builds cinematic websites, films and strategy for creators, candidates and companies who refuse to look like everyone else.</p>
    <p>Tell me what you're building. I'll tell you how we make people remember it.</p>
  </div>
  <ul class="svc" id="svc">{svc_html()}</ul>
  <div class="cta-row"><span class="k" style="color:var(--muted)">One email starts it</span>
  <a class="cta-big" href="#letters" data-u="rod" data-d="leooperations.com" data-s="New%20project%20with%20Rodriquez%20Wright%20II">Start your project <span aria-hidden="true">&rarr;</span></a></div>
</section>
<div class="peek" id="peek" aria-hidden="true"><img alt=""></div>

<section class="feature" id="letters" style="padding-top:0">
  <div class="folio"><span class="k">p. 34</span><span class="k">Letters</span><span class="k">Contact</span></div>
  <div class="letters">
    <figure><img {attrs(portrait)}></figure>
    <div>
      <h2 class="hed" style="font-size:clamp(48px,7vw,112px)">Let's build something <em>that wins.</em></h2>
      <a class="mail" href="#letters" data-u="rod" data-d="leooperations.com"><span class="k">Campaigns and consulting</span><b>Leo Operations</b><span class="em" data-u="rod" data-d="leooperations.com">Tap to email</span></a>
      <a class="mail" href="#letters" data-u="editor" data-d="washingtondcmagazine.com"><span class="k">Press and interviews</span><b>Washington DC Magazine</b><span class="em" data-u="editor" data-d="washingtondcmagazine.com">Tap to email</span></a>
      <div class="socials">{socials}</div>
    </div>
  </div>
</section>
</main>

<footer class="foot">
  <div class="foot-mast" aria-hidden="true">Wright<i>II</i></div>
  <nav class="deep" aria-label="More about Rodriquez Wright II"><a href="/about/">About Rodriquez Wright II</a><a href="/campaigns/">Campaigns</a><a href="/publisher/">Washington DC Magazine</a><a href="/writing/">Articles</a><a href="/guides/">Guides</a><a href="/photography/">Photography</a><a href="/film/">Film</a><a href="/rod212/">Rod212 music</a><a href="/press/">Press photos</a></nav>
  <div class="colophon"><span>&copy; 2026 Rodriquez Wright II</span><span>Issue No. II / Nashville and Washington</span><span>Designed by <a href="https://leooperations.com/" target="_blank" rel="noopener">Leo Operations</a></span><a href="#top">Back to the cover &uarr;</a></div>
</footer>

<div class="lb" id="lb" role="dialog" aria-modal="true" aria-label="Video player"><button class="lb-x" id="lbX" aria-label="Close video">&times;</button><div class="lb-frame" id="lbF"></div><a class="lb-yt" id="lbY" href="#" target="_blank" rel="noopener">Open on YouTube &rarr;</a></div>
'''
    return head + '<style>' + CSS + '</style>\n</head>\n<body>\n' + body + SCRIPT + '\n</body>\n</html>\n'

SCRIPT = r"""
<script>
/* Email addresses are assembled only after a real person interacts (anti-spam). */
(function(){
  function addr(el){return el.dataset.u+'@'+el.dataset.d}
  var shown=false;function reveal(){if(shown)return;shown=true;document.querySelectorAll('.em[data-u]').forEach(function(s){s.textContent=addr(s)})}
  ['pointerdown','touchstart','keydown','wheel'].forEach(function(ev){window.addEventListener(ev,reveal,{once:true,passive:true})});
  document.addEventListener('click',function(e){var a=e.target.closest('a[data-u]');if(!a)return;e.preventDefault();reveal();
    window.location.href='mai'+'lto:'+addr(a)+(a.dataset.s?('?subject='+a.dataset.s):'')});
})();
/* YouTube lightbox */
(function(){
  var lb=document.getElementById('lb'),f=document.getElementById('lbF'),y=document.getElementById('lbY'),last;
  function open(id){last=document.activeElement;f.innerHTML='<iframe src="https://www.youtube-nocookie.com/embed/'+id+'?autoplay=1&rel=0&modestbranding=1&playsinline=1" allow="autoplay; encrypted-media; fullscreen; picture-in-picture" allowfullscreen title="Video"></iframe>';
    y.href='https://www.youtube.com/watch?v='+id;lb.classList.add('open');document.getElementById('lbX').focus();if(window.__lenis)window.__lenis.stop()}
  function close(){lb.classList.remove('open');f.innerHTML='';if(window.__lenis)window.__lenis.start();if(last)last.focus()}
  document.addEventListener('click',function(e){var t=e.target.closest('[data-yt]');if(t){e.preventDefault();open(t.dataset.yt)}});
  document.getElementById('lbX').addEventListener('click',close);lb.addEventListener('click',function(e){if(e.target===lb)close()});
  document.addEventListener('keydown',function(e){if(e.key==='Escape'&&lb.classList.contains('open'))close()});
})();
/* hover-to-play film tiles (desktop) and in-view play (touch) */
(function(){
  function load(v){if(!v.src&&v.dataset.src)v.src=v.dataset.src}
  var tiles=document.querySelectorAll('.film,.reel-card');
  var hover=window.matchMedia('(hover:hover)').matches;
  tiles.forEach(function(t){var v=t.querySelector('video');if(!v)return;
    if(hover){t.addEventListener('mouseenter',function(){load(v);var p=v.play();if(p&&p.catch)p.catch(function(){});t.classList.add('playing')});
      t.addEventListener('mouseleave',function(){v.pause();t.classList.remove('playing')})}});
  var mil=document.querySelector('.mil-frame video');
  if('IntersectionObserver' in window){
    var io=new IntersectionObserver(function(es){es.forEach(function(en){var v=en.target;if(en.isIntersecting){load(v);var p=v.play();if(p&&p.catch)p.catch(function(){})}else v.pause()})},{rootMargin:'200px'});
    if(mil)io.observe(mil);
    if(!hover)tiles.forEach(function(t){var v=t.querySelector('video');if(v){io.observe(v);t.classList.add('playing')}});
  }
})();
/* service peek image */
(function(){
  var pk=document.getElementById('peek'),im=pk.querySelector('img');if(!window.matchMedia('(hover:hover)').matches)return;
  document.querySelectorAll('#svc a').forEach(function(a){a.addEventListener('mouseenter',function(){im.src=a.dataset.peek;pk.classList.add('on')});a.addEventListener('mouseleave',function(){pk.classList.remove('on')})});
  window.addEventListener('mousemove',function(e){pk.style.transform='translate('+(e.clientX+24)+'px,'+(e.clientY-90)+'px)'+(pk.classList.contains('on')?' scale(1)':' scale(.85)')},{passive:true});
})();
/* running head hide on scroll down + progress */
(function(){
  var rh=document.getElementById('rh'),pr=document.getElementById('prog'),y0=0;
  window.addEventListener('scroll',function(){var y=window.scrollY,h=document.documentElement.scrollHeight-innerHeight;pr.style.transform='scaleX('+(h>0?y/h:0)+')';
    if(y>y0&&y>400)rh.classList.add('hide');else rh.classList.remove('hide');y0=y},{passive:true});
})();
</script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/gsap.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/ScrollTrigger.min.js"></script>
<script src="https://unpkg.com/lenis@1.1.13/dist/lenis.min.js"></script>
<script>
(function(){
  var reduce=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var cover=document.getElementById('cover');
  // hero motion loop
  (function(){var v=document.querySelector('.hero-vid');if(!v||reduce)return;var c=navigator.connection;if(c&&(c.saveData||/2g/.test(c.effectiveType||'')))return;
    v.src=v.dataset.hero;v.addEventListener('playing',function(){v.classList.add('on')},{once:true});var p=v.play();if(p&&p.catch)p.catch(function(){})})();
  if(reduce||!window.gsap){return}
  gsap.registerPlugin(ScrollTrigger);
  if(window.Lenis){var lenis=new Lenis({lerp:.1});window.__lenis=lenis;lenis.on('scroll',ScrollTrigger.update);gsap.ticker.add(function(t){lenis.raf(t*1000)});gsap.ticker.lagSmoothing(0);
    document.querySelectorAll('a[href^="#"]').forEach(function(a){a.addEventListener('click',function(e){var id=a.getAttribute('href');if(id.length>1&&document.querySelector(id)&&!a.dataset.u){e.preventDefault();lenis.scrollTo(id,{offset:-56})}})})}

  // cover drops onto the desk
  var tl=gsap.timeline({defaults:{ease:'expo.out'}});
  tl.from(cover,{y:70,rotateX:14,rotateZ:-2.5,opacity:0,duration:1.6,onComplete:function(){cover.classList.add('shine')}})
    .from('.mast .word',{yPercent:35,opacity:0,duration:1.3},.35)
    .from('.mast .first, .mast .ii, .cv-top',{opacity:0,y:-10,duration:.9},.6)
    .from('.cl-r li, .cl-l > *, .bc',{opacity:0,y:18,stagger:.07,duration:.9},.8)
    .from('.toc li, .side .st, .toc h2, .side h2, .side .sig',{opacity:0,x:function(i,el){return el.closest('.toc')?-24:24},stagger:.05,duration:1},.7);

  // cover tilts with the pointer (desktop)
  if(window.matchMedia('(hover:hover) and (min-width:1181px)').matches){
    var rx=gsap.quickTo(cover,'rotateX',{duration:.8,ease:'power3'}),ry=gsap.quickTo(cover,'rotateY',{duration:.8,ease:'power3'});
    window.addEventListener('mousemove',function(e){if(window.scrollY>innerHeight)return;ry((e.clientX/innerWidth-.5)*7);rx(-(e.clientY/innerHeight-.5)*5)},{passive:true});
  }
  // cover lifts away as you scroll
  gsap.to('.cover-wrap',{yPercent:-8,scale:.96,ease:'none',scrollTrigger:{trigger:'.spread',start:'top top',end:'bottom top',scrub:true}});
  gsap.to('.cover-media',{yPercent:6,ease:'none',scrollTrigger:{trigger:'.spread',start:'top top',end:'bottom top',scrub:true}});

  // headlines rise in
  gsap.utils.toArray('.hed').forEach(function(h){gsap.from(h,{yPercent:18,opacity:0,duration:1.2,ease:'expo.out',scrollTrigger:{trigger:h,start:'top 88%'}})});
  gsap.utils.toArray('.folio').forEach(function(f){gsap.from(f,{scaleX:0,transformOrigin:'0 50%',duration:1.2,ease:'expo.out',scrollTrigger:{trigger:f,start:'top 92%'}})});
  // editor's letter underline
  ScrollTrigger.create({trigger:'.letter',start:'top 70%',once:true,onEnter:function(){document.querySelectorAll('.letter mark').forEach(function(m){m.classList.add('on')})}});
  // ledger counters
  document.querySelectorAll('[data-count]').forEach(function(el){var n=+el.dataset.count,o={v:0};
    ScrollTrigger.create({trigger:el,start:'top 90%',once:true,onEnter:function(){gsap.to(o,{v:n,duration:2,ease:'power2.out',onUpdate:function(){el.textContent=Math.round(o.v).toLocaleString()}})}})});
  var mn=document.getElementById('milNum'),mo={v:0};
  ScrollTrigger.create({trigger:mn,start:'top 85%',once:true,onEnter:function(){gsap.to(mo,{v:1000000,duration:2.6,ease:'power3.out',onUpdate:function(){mn.textContent=Math.round(mo.v).toLocaleString()}})}});
  // contact sheet frames develop in
  gsap.utils.toArray('.cs').forEach(function(c,i){gsap.from(c,{opacity:0,scale:.94,duration:.9,ease:'expo.out',delay:(i%6)*.05,scrollTrigger:{trigger:c,start:'top 92%'}})});
  // record rows
  gsap.utils.toArray('.rec, .ledger li, .press li, .svc li').forEach(function(r){gsap.from(r,{opacity:0,y:24,duration:.9,ease:'expo.out',scrollTrigger:{trigger:r,start:'top 92%'}})});
  // ROD212 outline drift
  gsap.fromTo('.artist-word',{xPercent:4},{xPercent:-10,ease:'none',scrollTrigger:{trigger:'.artist',start:'top bottom',end:'bottom top',scrub:true}});
  // in-frame columns parallax
  gsap.utils.toArray('.gcol').forEach(function(c){gsap.fromTo(c,{yPercent:-c.dataset.speed},{yPercent:+c.dataset.speed,ease:'none',scrollTrigger:{trigger:'.inframe-box',start:'top bottom',end:'bottom top',scrub:true}})});
  // image reveals
  gsap.utils.toArray('.strat figure img, .artist-photo img, .letters img').forEach(function(im){gsap.from(im,{clipPath:'inset(100% 0 0 0)',duration:1.4,ease:'expo.inOut',scrollTrigger:{trigger:im,start:'top 85%'}})});
})();
</script>"""

open('index.html', 'w').write(build())
print('index.html written', len(open('index.html').read()))
