import os
#!/usr/bin/env python3
"""Builds the deep pages of rodriquezwright.com: /about/, /campaigns/, /publisher/, /rod212/.
Facts come from the Wikipedia draft (sourced). Third-person voice, no em dashes."""
import json, os

SITE = 'https://rodriquezwright.com'
PERSON = SITE + '/#person'
NAV = [('About', '/about/'), ('Campaigns', '/campaigns/'), ('Publisher', '/publisher/'), ('Writing', '/writing/'), ('Guides', '/guides/'), ('Photography', '/photography/'), ('Film', '/film/'), ('Rod212', '/rod212/'), ('Press', '/press/'), ('Work with him', '/#hire')]

CSS = """
:root{--bg:#0c0812;--bg2:#1a1026;--ink:#ffffff;--ink2:#d9d2e6;--dim:#9d95ae;--faint:#6b6380;--line:rgba(242,193,78,.18);--gold:#f2c14e;--gold2:#ffd877;--purple:#4f2683;--purple2:#8357cf;
--display:"Anton",Impact,sans-serif;--serif:"Instrument Serif",Georgia,serif;--sans:"Inter Tight",system-ui,sans-serif;--mono:"Inter Tight",system-ui,sans-serif;--pad:clamp(18px,4vw,64px);--ease:cubic-bezier(.16,1,.3,1)}
*{box-sizing:border-box;margin:0;padding:0}
html{background:var(--bg);overflow-x:clip}
body{background:var(--bg);color:var(--ink);font-family:var(--sans);font-size:18px;line-height:1.7;-webkit-font-smoothing:antialiased;overflow-x:clip}
a{color:inherit}img{max-width:100%;display:block}
::selection{background:var(--gold);color:var(--bg)}
.lenis.lenis-smooth{scroll-behavior:auto!important}
.prog{position:fixed;left:0;top:0;height:2px;width:100%;background:var(--gold);transform-origin:left;transform:scaleX(0);z-index:60}
/* nav */
.top{position:fixed;top:0;left:0;right:0;z-index:50;display:flex;justify-content:space-between;align-items:center;gap:20px;padding:20px var(--pad) 26px;background:linear-gradient(180deg,rgba(12,8,18,.94) 0%,rgba(12,8,18,.75) 60%,rgba(12,8,18,0) 100%)}
.top .mark{font-family:var(--display);font-size:22px;letter-spacing:.02em;text-decoration:none;color:#fff;white-space:nowrap}
.top ul{list-style:none;display:flex;gap:clamp(12px,1.8vw,26px);flex-wrap:wrap;justify-content:flex-end}
.top li a{position:relative;font-size:11.5px;letter-spacing:.16em;text-transform:uppercase;color:#fff;text-decoration:none}
.top li a::after{content:"";position:absolute;left:0;bottom:-4px;height:1px;width:100%;background:currentColor;transform:scaleX(0);transform-origin:right;transition:transform .4s var(--ease)}
.top li a:hover::after,.top li a[aria-current]::after{transform:scaleX(1);transform-origin:left}
.menu{display:none;background:none;border:0;color:#fff;font:inherit;font-size:12px;letter-spacing:.18em;text-transform:uppercase;cursor:pointer}
/* hero */
.hero{position:relative;min-height:100svh;display:grid;align-items:end;overflow:hidden;isolation:isolate}
.hero .ph{position:absolute;inset:0;z-index:-2;clip-path:inset(18% 30% 18% 30%);will-change:clip-path}
.hero .ph img{width:100%;height:100%;object-fit:cover;object-position:50% 20%;transform:scale(1.15)}
.hero::after{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(180deg,rgba(12,8,18,.35) 0%,rgba(12,8,18,.05) 35%,rgba(12,8,18,.92) 88%,var(--bg) 100%)}
.hero-in{padding:0 var(--pad) clamp(48px,9vh,110px);max-width:1400px}
.kick{display:inline-flex;align-items:center;gap:14px;font-size:12px;letter-spacing:.26em;text-transform:uppercase;color:var(--gold)}
.kick::before{content:"";width:36px;height:1px;background:var(--gold)}
h1{font-family:var(--display);font-weight:400;text-transform:uppercase;font-size:clamp(54px,9.6vw,170px);line-height:.86;letter-spacing:-.005em;margin:18px 0 22px}
h1 .ln{display:block;overflow:hidden;padding-bottom:.04em}h1 .ln>span{display:inline-block}
h1 em,h2 em{font-family:var(--serif);font-style:italic;font-weight:400;text-transform:none;color:var(--gold);letter-spacing:0}
.dek{font-size:clamp(18px,1.6vw,23px);color:var(--ink2);max-width:760px;line-height:1.5}
.cue{position:absolute;right:var(--pad);bottom:clamp(48px,9vh,110px);writing-mode:vertical-rl;font-size:11px;letter-spacing:.3em;text-transform:uppercase;color:var(--dim)}
/* body */
main{max-width:860px;margin:0 auto;padding:clamp(60px,12vh,140px) var(--pad) 40px}
main h2{font-family:var(--display);font-weight:400;text-transform:uppercase;font-size:clamp(40px,5.4vw,80px);line-height:.92;margin:clamp(70px,12vh,130px) 0 22px}
main h2:first-child{margin-top:0}
main h3{font-size:12px;letter-spacing:.22em;text-transform:uppercase;color:var(--gold);margin:40px 0 12px;font-weight:500}
main p{margin:0 0 20px;color:var(--ink2)}
main p:first-child{font-size:clamp(20px,1.9vw,26px);line-height:1.5;color:var(--ink)}
main p a,main li a{color:var(--ink);text-decoration:none;background:linear-gradient(var(--gold),var(--gold)) 0 100%/100% 1px no-repeat;transition:background-size .4s var(--ease),color .3s}
main p a:hover,main li a:hover{color:var(--gold)}
main strong{color:var(--ink);font-weight:600}
.facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));border-top:1px solid var(--line);border-bottom:1px solid var(--line);margin:44px calc(-1*min(8vw,120px));}
.facts div{padding:30px 22px;border-right:1px solid var(--line)}.facts div:last-child{border-right:0}
.facts b{display:block;font-family:var(--display);font-weight:400;font-size:clamp(40px,4.4vw,68px);line-height:.95;color:var(--ink)}
.facts span{display:block;margin-top:10px;font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:var(--dim)}
.w-list{display:grid;gap:0;margin:10px 0 30px;border-top:1px solid var(--line)}
.w-item{border-bottom:1px solid var(--line);padding:26px 0;transition:padding .5s var(--ease)}
.w-item:hover{padding-left:18px}
.w-item h3{margin:8px 0 8px;font-family:var(--display);font-weight:400;font-size:clamp(24px,2.4vw,34px);line-height:1.05;text-transform:uppercase;letter-spacing:0;color:var(--ink)}
.w-item h3 a{color:inherit;text-decoration:none;background:none}.w-item:hover h3{color:var(--gold)}
.w-item p{margin:0;color:var(--dim);font-size:15.5px}
.ph-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:12px;margin:22px calc(-1*min(8vw,120px)) 40px}
.ph-grid figure{margin:0;border-radius:4px;overflow:hidden;background:var(--bg2);position:relative;aspect-ratio:4/5}
.ph-grid img{width:100%;height:100%;object-fit:cover;object-position:50% 25%;display:block;transition:transform 1.2s var(--ease),filter .6s;filter:grayscale(.35) brightness(.9)}
.ph-grid figure:hover img{transform:scale(1.06);filter:none}
.ph-grid figure::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,transparent 55%,rgba(12,8,18,.85));pointer-events:none}
.ph-grid figcaption{position:absolute;left:12px;right:12px;bottom:10px;z-index:2;font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:var(--ink)}
.press-grid{grid-template-columns:repeat(auto-fill,minmax(260px,1fr))!important}.press-grid figure{aspect-ratio:auto!important}.press-grid img{height:auto!important}
.fgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr))!important;gap:18px!important;margin:22px calc(-1*min(8vw,120px)) 40px!important}
.fl img{border-radius:4px!important;transition:transform 1.2s var(--ease)}.fl a{display:block;overflow:hidden;border-radius:4px;background:none!important}.fl:hover img{transform:scale(1.05)}
.fl figcaption{color:var(--ink);font-size:16px!important;margin-top:12px!important}.fl figcaption span{font-family:var(--sans)!important;color:var(--gold)!important}
ul.list{margin:0 0 20px 0;list-style:none;border-top:1px solid var(--line)}ul.list li{padding:14px 0;border-bottom:1px solid var(--line);color:var(--ink2)}
.src{border-top:1px solid var(--line);margin-top:90px;padding-top:26px}.src h3{margin-top:0}.src ul{list-style:none}.src li{font-size:14px;color:var(--dim);margin:8px 0}.src li a{color:var(--ink2)}
.next{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:1px;background:var(--line);border:1px solid var(--line);margin:90px calc(-1*min(8vw,120px)) 0}
.next a{display:block;padding:30px 26px;background:var(--bg);text-decoration:none;position:relative;overflow:hidden}
.next a::before{content:"";position:absolute;inset:0;background:var(--gold);transform:scaleY(0);transform-origin:bottom;transition:transform .5s var(--ease);z-index:0}
.next a:hover::before{transform:scaleY(1)}
.next a>*{position:relative;z-index:1;transition:color .3s}.next a:hover>*{color:var(--bg)}
.next span{font-size:11px;letter-spacing:.16em;text-transform:uppercase;color:var(--dim)}.next b{display:block;font-family:var(--display);font-weight:400;text-transform:uppercase;font-size:34px;line-height:1;margin-top:10px}
footer{border-top:1px solid var(--line);margin-top:110px;padding:34px var(--pad);display:flex;justify-content:space-between;flex-wrap:wrap;gap:14px;font-size:12px;letter-spacing:.1em;text-transform:uppercase;color:var(--faint)}
footer a{color:var(--dim);text-decoration:none}footer a:hover{color:var(--gold)}
.disco{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:18px;margin:26px calc(-1*min(8vw,120px))}
.disco details{border:1px solid var(--line);border-radius:4px;overflow:hidden;background:var(--bg2);transition:border-color .3s}
.disco details:hover{border-color:var(--gold)}
.disco summary{list-style:none;cursor:pointer}.disco summary::-webkit-details-marker{display:none}
.disco img{width:100%;height:auto;aspect-ratio:1;object-fit:cover;background:#1a1a1d}
.disco .t{display:block;padding:12px 12px 2px;font-size:14.5px;line-height:1.3;font-weight:600;color:var(--ink)}
.disco .y{display:block;padding:0 12px 12px;font-size:10.5px;letter-spacing:.12em;text-transform:uppercase;color:var(--dim)}
.disco ol{margin:0;padding:4px 12px 12px 30px;font-size:13.5px;color:var(--ink2)}.disco ol li{margin:4px 0}.disco ol a{color:var(--gold);text-decoration:none;background:none}
.disco .go{display:block;padding:0 12px 12px;font-size:10.5px;letter-spacing:.12em;text-transform:uppercase;color:var(--gold);text-decoration:none}
.rv{opacity:0;transform:translateY(40px)}
.cursor{position:fixed;left:0;top:0;width:12px;height:12px;border-radius:50%;background:#fff;mix-blend-mode:difference;pointer-events:none;z-index:90;transform:translate(-50%,-50%);transition:width .35s var(--ease),height .35s var(--ease)}
.cursor.big{width:64px;height:64px}
@media (max-width:860px){
 .top ul{display:none}.menu{display:block;margin-left:auto}
 .facts{grid-template-columns:repeat(2,minmax(0,1fr))!important}.facts div{padding:24px 16px}.facts div:nth-child(2n){border-right:0}
 .top.open{mix-blend-mode:normal;background:var(--bg);flex-wrap:wrap}
 .top.open nav{width:100%}
 .top.open ul{display:flex;flex-direction:column;width:100%;gap:16px;padding:20px 0 10px}
 .top.open li a{font-size:15px}
 body{font-size:17px}
 .facts,.ph-grid,.fgrid,.next,.disco{margin-left:0!important;margin-right:0!important}
 .facts div{border-bottom:1px solid var(--line)}
 .cue,.cursor{display:none}
}
@media (prefers-reduced-motion:reduce){.hero .ph{clip-path:none}.hero .ph img{transform:none}.rv{opacity:1;transform:none}}

/* v4 purple + gold */
body{background:radial-gradient(120% 60% at 50% 0%,#1c1030 0%,var(--bg) 60%) fixed}
.hero::after{background:linear-gradient(180deg,rgba(79,38,131,.45) 0%,rgba(12,8,18,.05) 38%,rgba(12,8,18,.9) 86%,var(--bg) 100%)}
.hero .ph img{filter:saturate(.9) contrast(1.05)}
h1 em,h2 em{font-family:var(--display);font-style:normal;text-transform:uppercase;color:var(--gold)}
main h2{color:var(--purple2)}
main h2 em{color:var(--gold)}
.kick{font-weight:600}
.top .mark::before{content:"";display:inline-block;width:14px;height:14px;margin-right:10px;border:2px solid var(--gold);transform:rotate(45deg) translateY(-2px)}
.facts b{color:var(--gold)}
.facts{background:rgba(79,38,131,.18)}
.ph-grid figure{border:1px solid rgba(242,193,78,.25);border-radius:10px}
::selection{background:var(--gold);color:var(--bg)}

/* phone polish */
.top{background:linear-gradient(180deg,var(--bg) 0%,rgba(12,8,18,.96) 55%,rgba(12,8,18,0) 100%)}
@media (max-width:860px){
 .ph-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
 .ph-grid figcaption{left:8px;right:8px;bottom:7px;font-size:11px;letter-spacing:.06em}
 .disco .y,.disco .go{font-size:11.5px}
 .fgrid .fl figcaption span{font-size:11.5px}
 .disco ol li{margin:0}.disco ol a{display:inline-block;padding:7px 0}
 .hero .ph img[src="/photos/p01.jpg"]{object-position:30% 22%}
}

/* photography hero: keep the title clear of the face on laptops */
@media (min-width:861px){
 .hero:has(img[src="/photos/p01.jpg"]) .hero-in{margin-left:auto;max-width:min(1100px,60vw);text-align:right}
 .hero:has(img[src="/photos/p01.jpg"]) .kick{flex-direction:row-reverse}
 .hero:has(img[src="/photos/p01.jpg"]) .dek{margin-left:auto}
 .hero:has(img[src="/photos/p01.jpg"]) .cue{display:none}
 .hero:has(img[src="/photos/p01.jpg"]) h1{font-size:clamp(54px,7.4vw,130px)}
}

/* portrait hero photos sit on the right on wide screens so the title never touches the face */
@media (min-width:861px){
 .hero:has(img[src="/img/rw-hall-suit.jpg"]) .ph,.hero:has(img[src="/img/capitol.jpg"]) .ph,.hero:has(img[src="/img/rw-press-suit.jpg"]) .ph{left:40%;-webkit-mask-image:linear-gradient(90deg,transparent 0,#000 24%);mask-image:linear-gradient(90deg,transparent 0,#000 24%)}
}

@media (min-width:1600px){
 .hero:has(img[src="/img/rw-hall-suit.jpg"]) .ph,.hero:has(img[src="/img/capitol.jpg"]) .ph,.hero:has(img[src="/img/rw-press-suit.jpg"]) .ph{left:50%}
}

/* short laptop screens: smaller hero title so it stays below faces */
@media (min-width:861px) and (max-height:820px){
 .hero h1{font-size:clamp(48px,6.6vw,104px);margin:12px 0 14px}
 .hero-in{padding-bottom:clamp(36px,6vh,70px)}
 .dek{font-size:17px}
}

/* big monitors: scale reading text and nav */
@media (min-width:1800px){main,.top,.hero-in .dek,.hero-in .kick{zoom:1.1}}
@media (min-width:2300px){main,.top,.hero-in .dek,.hero-in .kick{zoom:1.25}}

/* big monitors: let photo and film grids use the width */
@media (min-width:1800px){.ph-grid,.fgrid{width:min(1500px,74vw);margin-left:50%!important;margin-right:0!important;transform:translateX(-50%)}}
"""

MOTION = r"""<script src="https://cdn.jsdelivr.net/npm/gsap@3.13.0/dist/gsap.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.13.0/dist/ScrollTrigger.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/lenis@1.3.4/dist/lenis.min.js"></script>
<script>
(function(){
var top=document.querySelector('.top'),mb=document.querySelector('.menu');
mb.addEventListener('click',function(){var o=top.classList.toggle('open');mb.setAttribute('aria-expanded',o);mb.textContent=o?'Close':'Menu'});
if(!window.gsap)return;
gsap.registerPlugin(ScrollTrigger);
var reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
if(reduce)return;
var lenis=new Lenis({lerp:.1});lenis.on('scroll',ScrollTrigger.update);gsap.ticker.add(function(t){lenis.raf(t*1000)});gsap.ticker.lagSmoothing(0);
gsap.to('.prog',{scaleX:1,ease:'none',scrollTrigger:{start:0,end:'max',scrub:true}});
// split h1 into lines that rise
var h=document.querySelector('.hero h1');
if(h){var parts=h.innerHTML.split(/<br\s*\/?>/i);h.innerHTML=parts.map(function(p){return '<span class="ln"><span>'+p+'</span></span>'}).join('')}
var tl=gsap.timeline();
tl.to('.hero .ph',{clipPath:'inset(0% 0% 0% 0%)',duration:1.6,ease:'expo.inOut'})
  .to('.hero .ph img',{scale:1,duration:2,ease:'expo.out'},'-=1.2')
  .from('.hero h1 .ln>span',{yPercent:110,duration:1.1,ease:'expo.out',stagger:.08},'-=1.5')
  .from('.hero .kick,.hero .dek,.cue',{opacity:0,y:24,duration:.9,stagger:.08},'-=.9');
gsap.to('.hero .ph',{yPercent:14,ease:'none',scrollTrigger:{trigger:'.hero',start:'top top',end:'bottom top',scrub:true}});
gsap.to('.hero-in',{yPercent:-30,opacity:.1,ease:'none',scrollTrigger:{trigger:'.hero',start:'top top',end:'bottom top',scrub:true}});
document.querySelectorAll('main > *:not(script):not(style), .w-item, .ph-grid figure, .fl, .disco details, .next a, .facts div').forEach(function(el){
  el.classList.add('rv');
  ScrollTrigger.create({trigger:el,start:'top 92%',once:true,onEnter:function(){gsap.to(el,{opacity:1,y:0,duration:1.1,ease:'expo.out'})}});
});
document.querySelectorAll('.facts b').forEach(function(b){var m=b.textContent.match(/^([0-9][0-9,]*)(.*)$/);if(!m)return;var to=+m[1].replace(/,/g,''),suf=m[2],o={v:0};
  ScrollTrigger.create({trigger:b,start:'top 90%',once:true,onEnter:function(){gsap.to(o,{v:to,duration:2,ease:'expo.out',onUpdate:function(){b.textContent=Math.round(o.v).toLocaleString()+suf}})}})});
if(matchMedia('(pointer: fine)').matches){var c=document.querySelector('.cursor');var qx=gsap.quickTo(c,'x',{duration:.25,ease:'power3'}),qy=gsap.quickTo(c,'y',{duration:.25,ease:'power3'});
  addEventListener('mousemove',function(e){qx(e.clientX);qy(e.clientY)});
  document.querySelectorAll('a,summary,button').forEach(function(a){a.addEventListener('mouseenter',function(){c.classList.add('big')});a.addEventListener('mouseleave',function(){c.classList.remove('big')})});}
else{var c2=document.querySelector('.cursor');c2&&c2.remove()}
})();
</script>"""

CF_BEACON = "<script defer src=\"https://static.cloudflareinsights.com/beacon.min.js\" data-cf-beacon='{\"token\": \"66caa5cb01f04b5fbafa3c153c4d7309\"}'></script>"  # Cloudflare Web Analytics (added Nov 10 2026)

def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')

def discography():
    rel = json.load(open('data/discography.json'))
    cards = []
    for r in rel:
        kind = 'Single' if r['count'] == 1 else ('EP' if r['count'] <= 6 else 'Album')
        title = r['title'].replace(' - Single', '').replace(' - EP', '')
        who = '' if r['artist'] == 'Rod212' else f' &middot; {esc(r["artist"])}'
        tracks = ''.join(f'<li><a href="{t["url"]}" rel="noopener">{esc(t["title"])}</a></li>' for t in r['tracks'])
        cards.append(f'<details><summary><img src="{r["art"]}" alt="{esc(title)} cover art" loading="lazy" width="400" height="400">'
                     f'<span class="t">{esc(title)}</span><span class="y">{r["date"][:4]} &middot; {kind}{who}</span></summary>'
                     f'<ol>{tracks}</ol><a class="go" href="{r["url"]}" rel="noopener">Open in Apple Music</a></details>')
    n_tracks = sum(len(r['tracks']) for r in rel)
    ld = {"@context": "https://schema.org", "@type": "MusicGroup", "@id": SITE + '/rod212/#artist', "name": "Rod212",
          "url": SITE + '/rod212/', "member": {"@id": PERSON}, "foundingLocation": "Chicago, Illinois",
          "sameAs": ["https://music.apple.com/us/artist/1066113726", "https://open.spotify.com/artist/1VtIRrcWyxHXd5Fe2iEaRg",
                     "https://www.youtube.com/@Rod212Official", "https://musicbrainz.org/artist/97c666a3-d5a9-4b33-b8d0-c6ee26b16345",
                     "https://www.discogs.com/artist/10982258-Rod212", "https://genius.com/artists/Rod212", "https://www.bandsintown.com/a/15671105",
        "https://www.wikidata.org/wiki/Q141780060"],
          "album": [{"@type": "MusicAlbum", "name": r['title'], "datePublished": r['date'], "url": r['url'], "image": r['art'],
                     "numTracks": r['count'], "byArtist": {"@type": "MusicGroup", "name": r['artist']},
                     "track": [{"@type": "MusicRecording", "name": t['title'], "url": t['url']} for t in r['tracks']]} for r in rel]}
    return (f'<h2>The full <em>discography</em></h2>'
            f'<p>Every Rod212 release on Apple Music, newest first: {len(rel)} releases and {n_tracks} tracks. Tap a cover to see its tracks.</p>'
            f'<div class="disco">{"".join(cards)}</div>'
            f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>')

def page(slug, title, desc, kicker, h1, dek, img, img_alt, body, sources, about_type='AboutPage'):
    url = f'{SITE}/{slug}/'
    nav = ''.join(f'<li><a href="{h}"{" aria-current=\"page\"" if h == "/" + slug + "/" else ""}>{n}</a></li>' for n, h in NAV)
    others = [(n, h) for n, h in NAV[:6] if h != '/' + slug + '/']
    nxt = ''.join(f'<a href="{h}"><span>Rodriquez Wright II</span><b>{n}</b></a>' for n, h in others)
    src = ''.join(f'<li><a href="{u}" rel="noopener">{t}</a></li>' if u else f'<li>{t}</li>' for t, u in sources)
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": [about_type, "WebPage"] if about_type != 'WebPage' else "WebPage", "@id": url + '#page', "url": url, "name": title, "description": desc,
         "isPartOf": {"@id": SITE + '/#website'}, "about": {"@id": PERSON}, "mainEntity": {"@id": PERSON},
         "primaryImageOfPage": {"@type": "ImageObject", "url": SITE + '/' + img}},
        {"@type": "WebSite", "@id": SITE + '/#website', "url": SITE + '/', "name": "Rodriquez Wright II"},
        {"@type": "Person", "@id": PERSON, "name": "Rodriquez Wright II", "alternateName": ["Rod Wright", "Rod212", "Rodriquez Wright", "Rodriguez Wright", "Rodriguez Wright II", "Rod Wright II"], "url": SITE + '/'},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Rodriquez Wright II", "item": SITE + '/'},
            {"@type": "ListItem", "position": 2, "name": h1.replace('<em>', '').replace('</em>', ''), "item": url}]}]}
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta name="author" content="Rodriquez Wright II">
<meta name="theme-color" content="#4f2683">
<meta property="og:type" content="profile">
<meta property="og:site_name" content="Rodriquez Wright II">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/og.jpg">
<meta property="profile:first_name" content="Rodriquez"><meta property="profile:last_name" content="Wright">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" type="image/png" sizes="96x96" href="/favicon-96x96.png"><link rel="icon" type="image/png" sizes="192x192" href="/favicon-192x192.png"><link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Anton&family=Inter+Tight:wght@400;500;600;700&family=Instrument+Serif:ital@1&display=swap" rel="stylesheet">
<style>{CSS}</style>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<div class="prog" aria-hidden="true"></div><div class="cursor" aria-hidden="true"></div>
<header class="top"><a class="mark" href="/">RW II</a><button class="menu" aria-expanded="false" aria-controls="pnav">Menu</button><nav aria-label="Pages" id="pnav"><ul>{nav}</ul></nav></header>
<section class="hero"><div class="ph"><img src="/{img}" alt="{img_alt}"></div><div class="hero-in"><span class="kick">{kicker}</span><h1>{h1}</h1><p class="dek">{dek}</p></div><div class="cue" aria-hidden="true">Scroll</div></section>
<main>
{body}
<div class="next">{nxt}</div>
<div class="src"><h3>Sources</h3><ul>{src}</ul></div>
</main>
<footer><span>&copy; 2026 Rodriquez Wright II</span><span><a href="/">rodriquezwright.com</a> &middot; <a href="https://leooperations.com/team/rodriquez-wright-ii/">Leo Operations</a> &middot; <a href="https://www.washingtondcmagazine.com/author/rod/">Washington DC Magazine</a> &middot; <a href="https://about.me/rodriquezwrightii">About.me</a></span><span>Designed by <a href="https://leooperations.com/" target="_blank" rel="noopener">Leo Operations</a></span></footer>
{MOTION}
{CF_BEACON}
</body>
</html>
"""
    os.makedirs(slug, exist_ok=True)
    open(os.path.join(slug, 'index.html'), 'w').write(html)
    return url

SJR = ('Tennessee General Assembly, Senate Joint Resolution 905 (2012)', 'https://www.capitol.tn.gov/Bills/107/Bill/SJR0905.pdf')
LEO = ('Leo Operations, team page: Rodriquez Wright II', 'https://leooperations.com/team/rodriquez-wright-ii/')
VOICE = ('The Nashville Voice, "The Strategist Nashville Voters Never See" (Nov 4, 2026)', 'https://www.thevoicenashville.com/nashville/the-strategist-nashville-voters-never-see/')
WDCM = ('Washington DC Magazine, author page', 'https://www.washingtondcmagazine.com/author/rod/')

urls = []

urls.append(page('about', 'About Rodriquez Wright II | Strategist, Publisher, Artist',
  'Rodriquez Wright II is a Nashville-based political strategist, founder of Leo Operations, publisher of Washington DC Magazine and the recording artist Rod212.',
  'About', 'Rodriquez <em>Wright II</em>', 'Political strategist. Publisher. Recording artist. One person behind three very different rooms.',
  'img/rw-hall-suit.jpg', 'Rodriquez Wright II in a black suit',
  """
<p><strong>Rodriquez Wright II</strong>, known as <strong>Rod Wright</strong> (his first name is often misspelled "Rodriguez"), is an American political organizer, media entrepreneur and hip-hop recording artist based in Nashville, Tennessee. He founded the political consulting and media firm <a href="https://leooperations.com/">Leo Operations</a>, he is the founder and editor-in-chief of <a href="https://www.washingtondcmagazine.com/">Washington DC Magazine</a>, and he records and produces music under the name <a href="/rod212/">Rod212</a>.</p>
<div class="facts"><div><b>14 years</b><span>in campaigns</span></div><div><b>25 states</b><span>worked</span></div><div><b>1,000+</b><span>events photographed</span></div><div><b>2.8M+</b><span>Spotify streams as Rod212</span></div></div>
<h2>Early life and <em>education</em></h2>
<p>Wright grew up in Chicago and moved to Nashville to attend <strong>Tennessee State University</strong>, the historically Black university, where he studied English and was named to the dean's list. He went on to earn a Master of Public Administration at Tennessee State.</p>
<p>His first job in politics came at the State Capitol. During the 2012 session of the 107th Tennessee General Assembly he served as a legislative intern for State Senator Ophelia Ford. The legislature recognized that work in <a href="https://www.capitol.tn.gov/Bills/107/Bill/SJR0905.pdf">Senate Joint Resolution 905</a>, which commended him for his service. He also interned with the Tennessee Democratic Party.</p>
<h2>A career in <em>three parts</em></h2>
<h3>The strategist</h3>
<p>Since 2012 Wright has organized, managed and advised campaigns from Nashville school board races to statewide ballot measures and a presidential primary. He was Tennessee organizing director for Michael Bloomberg's 2020 presidential campaign, managed Nashville District Attorney Glenn Funk's 2022 re-election, and has directed field programs in more than two dozen states. The full record is on the <a href="/campaigns/">campaigns page</a>.</p>
<h3>The publisher</h3>
<p>Wright founded Washington DC Magazine, an independent publication covering politics, business, culture and the people shaping the capital, and he serves as its editor-in-chief. He reports and photographs for the magazine himself, and he is a member of the National Association of Black Journalists. More on the <a href="/publisher/">publisher page</a>.</p>
<h3>The artist</h3>
<p>As Rod212, Wright writes, produces and shoots independent hip-hop and R&amp;B. His songs have passed 2.8 million streams on Spotify, and his music has been covered by The Source, EarMilk and Wordplay Magazine. More on the <a href="/rod212/">Rod212 page</a>.</p>
<h2>Behind the <em>camera</em></h2>
<p>Much of Leo Operations' work is visual. Wright has photographed more than 1,000 events, from campaign launches and legislative sessions to galas and HBCU homecomings, and the firm's photo and video clients have included Nashville Mayor Freddie O'Connell, members of the Tennessee General Assembly, the Memphis Grizzlies, the National Black Caucus of State Legislators and Meharry Medical College.</p>
""", [SJR, LEO, WDCM, ('The Source, "Rod212 Continues His 2022 Dominance With Pro-Humanity Single Social Privilege" (Oct 21, 2022)', 'https://thesource.com/2022/10/21/rod212-continues-his-2022-dominance-with-pro-humanity-single-social-privilege/')], 'ProfilePage'))

urls.append(page('campaigns', 'Rodriquez Wright II | Political Strategist and Campaign Manager',
  'The political career of Rodriquez Wright II: Nashville races, national field programs, Bloomberg 2020 in Tennessee, and campaign management through Leo Operations.',
  'The strategist', 'Fourteen years in <em>campaigns</em>', 'From a Nashville school board race to a presidential primary, the record of a field organizer turned campaign manager.',
  'img/capitol.jpg', 'Rodriquez Wright II at the U.S. Capitol',
  """
<p>Rodriquez Wright II has worked in campaigns since 2012, first in Nashville, then across the country as a field director, and now through his own firm, <a href="https://leooperations.com/">Leo Operations</a>. His work centers on field organizing, voter contact and campaign management.</p>
<h2>Nashville, <em>2012 to 2015</em></h2>
<p>Wright started while still a student at Tennessee State University. In 2012 he was a Davidson County field organizer for the Tennessee Democratic Party and a field organizer for Sharon Gentry's re-election to the Metro Nashville school board, where Gentry defeated 27-year incumbent Ed Kindall. From 2013 to 2015 he worked for the Nashville public affairs firm Calvert Street Group. In 2014 he managed Allegra Walker's campaign for Davidson County General Sessions judge and consulted for Kelvin Jones's campaign for Circuit Court judge.</p>
<p>In 2015 he was deputy campaign manager and then campaign manager for former vice mayor Howard Gentry's campaign for mayor of Nashville, then community outreach director for David Fox in the September runoff.</p>
<h2>National field work, <em>2015 to 2020</em></h2>
<p>From 2015 to 2016 Wright was a campaign associate with Revolution Field Strategies, a Boston canvassing firm, directing petition drives and canvass programs in several states. They included the signature drive for a Massachusetts ballot initiative on hospital prices and the drive for Montana's I-181 brain research bond program. He also worked on Hillary Clinton's 2016 New Hampshire primary campaign.</p>
<ul class="list">
<li><strong>2017:</strong> field director for canvassing on Kansas City's $800 million general obligation bond package, which voters approved.</li>
<li><strong>2017 to 2018:</strong> campaign manager for Omar Passons's campaign for the San Diego County Board of Supervisors.</li>
<li><strong>2018:</strong> directed petition drives for Arizona's Invest in Ed initiative, which submitted about 270,000 signatures, and for the one-cent transportation tax in Hillsborough County, Florida, which voters approved.</li>
<li><strong>2018:</strong> Tennessee state project director for BlackPAC.</li>
<li><strong>2019:</strong> directed the Chicago canvass for The Black Institute's #KeepStarz campaign.</li>
<li><strong>December 2019:</strong> named Tennessee organizing director for Michael Bloomberg's 2020 presidential campaign, which opened its state headquarters in Nashville that month.</li>
</ul>
<h2>Leo <em>Operations</em></h2>
<p>Wright founded Leo Operations, a Nashville firm providing campaign management, field strategy, media production and digital marketing for campaigns, elected officials, nonprofits and businesses. Through the firm he was campaign manager for District Attorney Glenn Funk's 2022 re-election, and digital consultant to Metro Council at-large members Zulfat Suara and Burkley Allen in 2019 and 2023. In 2023 Suara and Allen were re-elected as part of the first at-large Metro Council delegation made up entirely of women. He is also digital consultant to Sharon Hurt's 2026 campaign for Davidson County Clerk.</p>
<p>In 2023 the firm was a field consultant for SEIU Virginia during that year's Virginia General Assembly elections. Its photo and video clients have included Nashville Mayor Freddie O'Connell, state legislators Justin Jones, London Lamar, Charlane Oliver, Gloria Johnson, Jesse Chism and Heidi Campbell, and Dan Osborn's 2024 U.S. Senate campaign in Nebraska.</p>
""", [LEO, SJR, VOICE]))

urls.append(page('publisher', 'Rodriquez Wright II | Founder and Editor-in-Chief, Washington DC Magazine',
  'Rodriquez Wright II is the publisher and editor-in-chief of Washington DC Magazine, official media partner of the DC Chamber of Commerce 2026 Chamber\'s Choice Gala, with interviews of John Wall and Cora Masters Barry.',
  'The publisher', 'Washington DC <em>Magazine</em>', 'Founder and editor-in-chief of an independent magazine from the nation’s capital.',
  'img/hall.jpg', 'Rodriquez Wright II',
  """
<p>Rodriquez Wright II is the founder and editor-in-chief of <a href="https://www.washingtondcmagazine.com/">Washington DC Magazine</a>, an independent digital publication covering politics, business, culture, sports and lifestyle in Washington, D.C., Northern Virginia and suburban Maryland, with a national lens on the people and decisions that come out of the capital.</p>
<h2>What the magazine <em>covers</em></h2>
<p>Its coverage areas include federal and local politics, Black culture and nightlife, Howard University and other historically Black colleges and universities, and a Gen Z DC section on the city's younger residents. The magazine publishes <strong>The DC Insider</strong>, a newsletter, and <strong>The District Daily</strong>, a collection of free daily puzzle games built around the city.</p>
<h2>The editor's <em>role</em></h2>
<p>As editor-in-chief, Wright sets the publication's editorial direction and standards, and he reports and photographs stories himself. He is a member of the National Association of Black Journalists.</p>
<p>In September 2026 he covered the Congressional Black Caucus Foundation's 50th Phoenix Awards Dinner, which closed its Annual Legislative Conference. For that story he interviewed honoree Viola Davis and Representative Ilhan Omar of Minnesota about the next generation of Black political leadership.</p>
<p>In November 2026 the magazine was the official media partner of the DC Chamber of Commerce's 2026 Chamber's Choice Awards &amp; Gala, held at the Marriott Marquis in Washington. Ahead of the gala Wright interviewed two of the night's honorees: former Washington Wizards All-Star <a href="https://www.washingtondcmagazine.com/be-a-good-person-first-john-wall-on-dc-his-mother-and-the-legacy-he-is-still-building/">John Wall</a>, the Community Icon honoree, and former D.C. First Lady <a href="https://www.washingtondcmagazine.com/cora-masters-barry-never-chased-a-legacy-at-81-she-looks-back-on-one/">Cora Masters Barry</a>, the Legacy Award honoree. He photographed the evening, including Mayor Muriel Bowser accepting the Lifetime Achievement in Public Service award, for the magazine's <a href="https://www.washingtondcmagazine.com/honoring-leadership-inspiring-progress-inside-the-dc-chambers-2026-chambers-choice-awards-and-gala/">gala coverage</a>.</p>
<figure class="dcc"><img src="/dcchamber/rodriquez-wright-ii-john-wall-dc-chamber-gala-2026.jpg" width="1400" height="934" alt="Rodriquez Wright II with John Wall at the DC Chamber of Commerce 2026 Chamber's Choice Awards and Gala" loading="lazy" style="width:100%;height:auto;border-radius:6px"><figcaption>Rodriquez Wright II with John Wall at the 2026 Chamber's Choice Awards &amp; Gala.</figcaption></figure>
<h2>Where campaigns meet <em>the newsroom</em></h2>
<p>Wright came to publishing from campaigns, and the magazine reflects that: it covers power the way an organizer sees it, through the people on the ground as well as the officials at the podium. His reporting and photography appear on his <a href="https://www.washingtondcmagazine.com/author/rod/">author page</a>.</p>
""", [WDCM, ('Washington DC Magazine', 'https://www.washingtondcmagazine.com/')]))

urls.append(page('rod212', 'Rod212 | Official Site of the Rapper and Producer Rodriquez Wright II',
  'Rod212 is the music of Rodriquez Wright II: independent hip-hop and R&B, self-produced, 2.8 million Spotify streams, covered by The Source, EarMilk and Wordplay.',
  'The artist', 'Rod<em>212</em>', 'The music of Rodriquez Wright II. Independent, self-produced, and shot by the artist himself.',
  'img/hero.jpg', 'Rodriquez Wright II, known as Rod212',
  """
<p><strong>Rod212</strong> is the stage name of Rodriquez Wright II, an independent hip-hop and R&amp;B artist, producer and filmmaker from Chicago, now based in Nashville. He releases his music on his own Rod212 imprint and writes, produces and shoots his own work.</p>
<div class="facts"><div><b>2.8M+</b><span>Spotify streams, top songs</span></div><div><b>815K</b><span>For The Summer</span></div><div><b>4.3M</b><span>TikTok views on For The Summer</span></div><div><b>170+</b><span>credits on Muso.ai</span></div></div>
<h2>The <em>releases</em></h2>
<p>His early singles included "Trained to Go" (2021), with Jesse LeProtti and YSN Flow, and "Too Much" and "For The Summer" (2022). "For The Summer" spread on TikTok, where creators' videos using the song drew millions of views, and it has since passed 800,000 Spotify streams.</p>
<p>His 2022 single "Social Privilege," which addresses the history of slavery and racism and their present-day effects, was covered by <a href="https://thesource.com/2022/10/21/rod212-continues-his-2022-dominance-with-pro-humanity-single-social-privilege/">The Source</a>. In 2023 he released a run of singles including "She Was Like," "Gone," "Two Cups" and "Really Not Okay"; the last, featuring Sal Ly and Rico Maz, was covered by <a href="https://earmilk.com/2023/01/28/rod212-offers-up-an-anthem-for-love-and-heartbreak-on-really-not-okay/">EarMilk</a> and <a href="https://www.wordplaymagazine.com/blog-1/2023/1/31/rod212-ft-sal-ly-rico-maz-really-not-okay-single">Wordplay Magazine</a>.</p>
<p>In 2024 he released "She Right There" with Evan Joseph, and in 2025 he released "Monday" with an official music video that has passed one million YouTube views. His other music videos include "On The Water," "Expensive Love" and "Wind It," featuring Young Dave.</p>
<h2>Listen and <em>watch</em></h2>
<ul class="list">
<li><a href="https://open.spotify.com/artist/1VtIRrcWyxHXd5Fe2iEaRg">Spotify</a></li>
<li><a href="https://music.apple.com/us/artist/1066113726">Apple Music</a></li>
<li><a href="https://www.youtube.com/@Rod212Official">YouTube</a></li>
<li><a href="https://soundcloud.com/rod212">SoundCloud</a></li>
<li><a href="https://www.instagram.com/rod212/">Instagram</a></li>
<li><a href="https://genius.com/artists/Rod212">Genius</a> (lyrics)</li>
<li><a href="https://www.bandsintown.com/a/15671105">Bandsintown</a> (shows)</li>
<li><a href="https://www.discogs.com/artist/10982258-Rod212">Discogs</a> and <a href="https://musicbrainz.org/artist/97c666a3-d5a9-4b33-b8d0-c6ee26b16345">MusicBrainz</a> (discography data)</li>
</ul>
""" + discography() + """
<h2>One artist, <em>two names</em></h2>
<p>Off the mic, Rod212 is Rodriquez Wright II: political strategist, founder of Leo Operations and publisher of Washington DC Magazine. Read the full story on the <a href="/about/">about page</a>.</p>
""", [('The Source (Oct 21, 2022)', 'https://thesource.com/2022/10/21/rod212-continues-his-2022-dominance-with-pro-humanity-single-social-privilege/'),
      ('EarMilk (Jan 28, 2023)', 'https://earmilk.com/2023/01/28/rod212-offers-up-an-anthem-for-love-and-heartbreak-on-really-not-okay/'),
      ('Wordplay Magazine (Jan 31, 2023)', 'https://www.wordplaymagazine.com/blog-1/2023/1/31/rod212-ft-sal-ly-rico-maz-really-not-okay-single'),
      ('Mystic Sons, "Getting To Know... Rod212" (Jan 30, 2023)', 'https://www.mysticsons.com/article/getting-know-rod212'),
      ('Muso.ai credits profile', 'https://muso.ai/profile/fe1684e2-ac56-4df6-b3e9-57a88d01f90d')], 'WebPage'))

import json as _j
_A = _j.load(open('data/wdcm_articles.json'))
def _writing_body():
    items = ''.join(f'<article class="w-item"><span class="kick">{esc(a["date"][:4])} &middot; Washington DC Magazine</span><h3><a href="{a["url"]}">{esc(a["title"])}</a></h3><p>{esc(a["excerpt"])}</p></article>' for a in _A)
    return f"""
<p>Rodriquez Wright II reports, interviews and photographs for <a href="https://www.washingtondcmagazine.com/">Washington DC Magazine</a>, the publication he founded and edits. Below is his bylined work, newest first. The full archive lives on his <a href="https://www.washingtondcmagazine.com/author/rod/">author page</a>.</p>
<div class="facts"><div><b>{len(_A)}</b><span>bylined stories</span></div><div><b>Politics</b><span>Congress and the CBC</span></div><div><b>Culture</b><span>artists and interviews</span></div><div><b>DC</b><span>local coverage</span></div></div>
<h2>Bylined <em>stories</em></h2>
<div class="w-list">{items}</div>
<h2>On the <em>beat</em></h2>
<p>His reporting covers Congress and the Congressional Black Caucus, Washington's arts scene, independent musicians and the people shaping the capital. He also writes the magazine's editor's notes.</p>
"""
urls.append(page('writing', 'Rodriquez Wright II | Articles and Interviews, Washington DC Magazine',
  'Articles, interviews and reporting by Rodriquez Wright II (Rod Wright), founder and editor-in-chief of Washington DC Magazine: politics, the CBC, artists and DC culture.',
  'The writer', 'Articles and <em>interviews</em>', 'Reporting and interviews by Rodriquez Wright II for Washington DC Magazine.',
  'img/hall.jpg', 'Rodriquez Wright II', _writing_body(), [WDCM, ('Washington DC Magazine', 'https://www.washingtondcmagazine.com/')], 'CollectionPage'))

import glob as _g, re as _re
def _load_guides():
    out = []
    for f in sorted(_g.glob(os.path.expanduser('~/projects/leooperations-site/_src/guides/md/*.md'))):
        m = _re.match(r'^---\n(.*?)\n---\n', open(f).read(), _re.S)
        if not m: continue
        d = dict((l.split(':', 1)[0].strip(), l.split(':', 1)[1].strip()) for l in m.group(1).split('\n') if ':' in l)
        out.append(d)
    return out
_G = _load_guides()
_GCATS = ['Campaigns', 'Field', 'Media', 'Organizing', 'Weddings']
def _guides_body():
    secs = ''
    for c in _GCATS:
        items = ''.join(f'<article class="w-item"><span class="kick">{esc(c)} &middot; Leo Operations</span><h3><a href="https://leooperations.com/guides/{g["slug"]}/">{esc(g["h1"])}</a></h3><p>{esc(g.get("dek",""))}</p></article>' for g in _G if g.get('category') == c)
        if items: secs += f'<h2>{esc(c)}</h2><div class="w-list">{items}</div>'
    return f"""
<p>Rodriquez Wright II wrote these {len(_G)} in-depth guides for <a href="https://leooperations.com/">Leo Operations</a>, the national field, media and creative firm he founded in 2019. They draw on political campaign work going back to 2012: running for office, building a campaign budget, voter registration and get-out-the-vote programs, political TV and digital advertising, organizing events, and wedding photography and film.</p>
<div class="facts"><div><b>{len(_G)}</b><span>guides</span></div><div><b>650,000+</b><span>doors knocked by Leo field programs</span></div><div><b>25</b><span>states with campaign work</span></div><div><b>1,000+</b><span>events photographed</span></div></div>
{secs}
<p>Browse every guide on the <a href="https://leooperations.com/guides/">Leo Operations guides page</a>.</p>
"""
if _G:
    urls.append(page('guides', 'Rodriquez Wright II | Guides on Campaigns, Field, Media and Weddings',
      'In-depth guides by Rodriquez Wright II (Rod Wright) for Leo Operations: campaign costs and budgets, voter registration, GOTV, political ads, organizing events and wedding photo and film.',
      'The guides', 'Guides by <em>Rodriquez Wright II</em>', 'In-depth guides on campaigns, field, media, organizing and weddings, written for Leo Operations.',
      'img/hall.jpg', 'Rodriquez Wright II', _guides_body(), [('Leo Operations guides', 'https://leooperations.com/guides/')], 'CollectionPage'))

_SHOT = [('beyonce','Beyoncé'),('metgala','The Met Gala'),('jayz','JAY-Z'),('jeezy','Jeezy'),('warnock','Sen. Raphael Warnock'),('patti','Patti LaBelle'),('sharpton','Rev. Al Sharpton'),('booker','Sen. Cory Booker'),('paris','Paris Hilton'),('firsttake','ESPN First Take'),('ludacris','Ludacris'),('carmelo','Carmelo Anthony')]
def _photo_body():
    grid = ''.join(f'<figure><img src="/img/shot/{s}.jpg" alt="{esc(n)} photographed by Rod Wright" loading="lazy"><figcaption>{esc(n)}</figcaption></figure>' for s, n in _SHOT)
    return f"""
<p><strong>Rod Wright</strong>, legally Rodriquez Wright II, is a photographer and filmmaker based in Nashville who has photographed more than 1,000 events. His work spans red carpets, concerts, political campaigns, galas, HBCU homecomings and weddings, and it runs through <a href="https://leooperations.com/">Leo Operations</a>, the media firm he founded, and <a href="https://www.washingtondcmagazine.com/">Washington DC Magazine</a>, where he shoots his own stories.</p>
<div class="facts"><div><b>1,000+</b><span>events photographed</span></div><div><b>56</b><span>films on YouTube</span></div><div><b>4K</b><span>cinema and drone</span></div><div><b>Nashville</b><span>and nationwide</span></div></div>
<h2>In the <em>room</em></h2>
<p>His lens has covered Beyoncé, JAY-Z, Patti LaBelle, Paris Hilton, Sen. Raphael Warnock, Sen. Cory Booker, Rev. Al Sharpton and the Met Gala.</p>
<div class="ph-grid">{grid}</div>
<h2>Events and <em>politics</em></h2>
<p>For campaigns and elected officials he shoots launches, swearing-ins, legislative sessions and election nights. Clients have included Nashville Mayor Freddie O'Connell, members of the Tennessee General Assembly, the National Black Caucus of State Legislators and the Memphis Grizzlies.</p>
<h2>Weddings</h2>
<p>Through Leo Operations, Wright and his team photograph and film weddings with coordinated photo, 4K video and drone coverage. See the <a href="https://leooperations.com/weddings/">wedding photography and film page</a> for recent couples and the highlight reel.</p>
<h2>See the <em>work</em></h2>
<ul class="list">
<li><a href="https://rodwrightphotography.pixieset.com/">Rod Wright Photography galleries</a> on Pixieset</li>
<li><a href="https://commons.wikimedia.org/wiki/Category:Photographs_by_Rod_Wright">Campaign photographs by Rod Wright</a> on Wikimedia Commons</li>
<li><a href="https://www.youtube.com/@leooperations">Leo Operations films</a> on YouTube</li>
<li><a href="https://www.instagram.com/rod212/">Instagram @rod212</a></li>
<li><a href="https://leooperations.com/nashville-photographer/">Book a Nashville event photographer</a> and <a href="https://leooperations.com/nashville-videographer/">videographer</a></li>
</ul>
<h2>Questions about <em>Rod Wright</em></h2>
<h3>Who is Rod Wright, the photographer?</h3>
<p>Rod Wright is the working name of Rodriquez Wright II, a Nashville photographer and filmmaker and the founder of Leo Operations. He has photographed more than 1,000 events, including the Met Gala, Beyoncé, JAY-Z and Washington's 2026 DC Chamber gala.</p>
<h3>Where is Rod Wright Photography based?</h3>
<p>Rod Wright Photography is based in Nashville, Tennessee, and shoots across the country, with regular work in Washington, D.C.</p>
<h3>How do I book Rod Wright?</h3>
<p>Bookings go through <a href="https://leooperations.com/nashville-photographer/">Leo Operations</a>. Galleries from past events are on <a href="https://rodwrightphotography.pixieset.com/">Pixieset</a>.</p>
<script type="application/ld+json">{json.dumps({"@context":"https://schema.org","@graph":[
 {"@type":"Person","@id":PERSON,"name":"Rodriquez Wright II","alternateName":["Rod Wright","Rod Wright Photography"],"jobTitle":["Photographer","Filmmaker"],"homeLocation":{"@type":"City","name":"Nashville","address":{"@type":"PostalAddress","addressLocality":"Nashville","addressRegion":"TN","addressCountry":"US"}},"sameAs":["https://rodwrightphotography.pixieset.com/","https://www.instagram.com/rod212/","https://commons.wikimedia.org/wiki/Category:Photographs_by_Rod_Wright"]},
 {"@type":"FAQPage","mainEntity":[
  {"@type":"Question","name":"Who is Rod Wright, the photographer?","acceptedAnswer":{"@type":"Answer","text":"Rod Wright is the working name of Rodriquez Wright II, a Nashville photographer and filmmaker and the founder of Leo Operations. He has photographed more than 1,000 events."}},
  {"@type":"Question","name":"Where is Rod Wright Photography based?","acceptedAnswer":{"@type":"Answer","text":"Nashville, Tennessee, with work across the country, including Washington, D.C."}},
  {"@type":"Question","name":"How do I book Rod Wright?","acceptedAnswer":{"@type":"Answer","text":"Bookings go through Leo Operations at leooperations.com/nashville-photographer/."}}]}]}, ensure_ascii=False)}</script>
"""
urls.append(page('photography', 'Rod Wright, Photographer | Rod Wright Photography, Nashville',
  'Rod Wright (Rodriquez Wright II) is a Nashville photographer and filmmaker. Rod Wright Photography: 1,000+ events, Beyoncé, JAY-Z, the Met Gala, campaigns, galas and weddings.',
  'Nashville photographer', 'Rod Wright, <em>Photographer</em>', 'Rod Wright Photography: red carpets, campaigns, concerts and weddings, shot by Rodriquez Wright II in Nashville and nationwide.',
  'photos/p01.jpg', 'Rod Wright behind the camera', _photo_body(), [LEO, WDCM, ('Rod Wright Photography on Pixieset', 'https://rodwrightphotography.pixieset.com/')], 'CollectionPage'))


_FILMS = [('crockett','-SaLiefOkeg','Endorsement','Rep. Jasmine Crockett for Nick Pittman'),('soul','F9tvytpw5NQ','Live event','Psiryn and Kandi Burruss at Soul Nashville'),
 ('bane','lY6nIvzoIkk','Feature','Desmond Bane honored by TCU'),('aone','HUjsE4HyVJA','Event film','DJ AOne 40th at Madison Square Garden'),
 ('tsu','eOfr7Vq8b_M','Event film','TSU Homecoming 2025 with Jeezy'),('jetcars','vOdIz2j5N8I','Brand film','Music City Exotic Jetcars'),
 ('pulley','uJxt1Ir5ivo','Campaign ad','Russ Pulley for Council'),('privy','Ex3EG3RylKg','Live event','Privy All White Concert'),
 ('sierra','3y48WGfnzUA','Documentary','Sierra Club at Rio Salado, Phoenix'),('mc3','ymN1v9eCF4A','Graduation film','Music City Construction Careers')]
def _film_body():
    grid = ''.join(f'<figure class="fl"><a href="https://www.youtube.com/watch?v={y}" rel="noopener"><img src="/work/{k}.jpg" alt="{esc(t)}, filmed by Rodriquez Wright II" loading="lazy"></a><figcaption><span>{esc(c)}</span>{esc(t)}</figcaption></figure>' for k, y, c, t in _FILMS)
    return f"""
<style>.fgrid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px;margin:18px 0 34px}}.fl{{margin:0}}.fl img{{width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:12px}}.fl figcaption{{font-size:15px;margin-top:8px;line-height:1.4}}.fl figcaption span{{display:block;font-family:var(--mono);font-size:10.5px;letter-spacing:.12em;text-transform:uppercase;color:var(--gold)}}</style>
<p><strong>Rodriquez Wright II</strong>, known as Rod Wright, is a videographer and filmmaker based in Nashville. He directs and shoots campaign ads, endorsement videos, event films, brand films and documentaries through <a href="https://leooperations.com/">Leo Operations</a>, the media and campaign firm he founded, and he films the music videos for his own work as the artist <a href="/rod212/">Rod212</a>.</p>
<div class="facts"><div><b>56</b><span>films on YouTube</span></div><div><b>4K</b><span>cinema and drone</span></div><div><b>1,000+</b><span>events covered</span></div><div><b>Nashville</b><span>and nationwide</span></div></div>
<h2>Selected <em>films</em></h2>
<p>A cross-section of recent work. Each one opens on YouTube.</p>
<div class="fgrid">{grid}</div>
<h2>Campaign and <em>constituent</em> video</h2>
<p>Much of his film work is political: launch videos, endorsements, campaign ads and constituent outreach for candidates and elected officials. That includes endorsement and outreach films for South Carolina legislators, collected on the <a href="https://leooperations.com/south-carolina/">Leo Operations South Carolina page</a>, and the <a href="https://leooperations.com/political-video-production/">political video production</a> work Leo does for campaigns across the country.</p>
<h2>Churches, weddings and <em>brands</em></h2>
<p>He also films church anniversaries, sermon clips and ministry films (see <a href="https://leooperations.com/churches/">church photo and film</a>), weddings with coordinated photo, video and drone coverage (see <a href="https://leooperations.com/weddings/">weddings</a>), and brand, recruitment and graduation films for companies and training programs.</p>
<h2>Watch more</h2>
<ul class="list">
<li><a href="https://www.youtube.com/@leooperations">Leo Operations on YouTube</a>, 56 films</li>
<li><a href="https://www.youtube.com/@Rod212Official">Rod212 on YouTube</a>, music videos</li>
<li><a href="/photography/">Rod Wright Photography</a></li>
<li><a href="https://leooperations.com/nashville-videographer/">Hire a Nashville videographer</a> or a <a href="https://leooperations.com/video-production-company/">video production company</a></li>
</ul>
"""
urls.append(page('film', 'Rodriquez Wright II | Videographer and Filmmaker, Rod Wright Films',
  'Rodriquez Wright II (Rod Wright) is a Nashville videographer and filmmaker: campaign ads, endorsements, event films, documentaries and music videos through Leo Operations.',
  'The filmmaker', 'Rod Wright <em>Films</em>', 'Campaign ads, event films and documentaries, directed and shot by Rodriquez Wright II.',
  'photos/p04.jpg', 'Rodriquez Wright II filming an event', _film_body(), [LEO, ('Leo Operations on YouTube', 'https://www.youtube.com/@leooperations')], 'CollectionPage'))

PRESS = [
 ('rodriquez-wright-headshot', 'Rodriquez Wright, official headshot', 'Official headshot'),
 ('rodriquez-wright-portrait', 'Rodriquez Wright seated in a gallery, wearing a black suit', 'Portrait'),
 ('rodriquez-wright-us-capitol', 'Rodriquez Wright at the U.S. Capitol in Washington', 'U.S. Capitol'),
 ('rodriquez-wright-harvard', 'Rodriquez Wright in a Harvard lecture hall', 'Harvard'),
 ('rodriquez-wright-john-wall', 'Rodriquez Wright with John Wall at the DC Chamber of Commerce 2026 Chamber\'s Choice Awards and Gala', 'With John Wall'),
 ('rodriquez-wright-ja-morant', 'Rodriquez Wright with Ja Morant of the Memphis Grizzlies', 'With Ja Morant'),
 ('rodriquez-wright-jaren-jackson-jr', 'Rodriquez Wright with Jaren Jackson Jr. of the Memphis Grizzlies', 'With Jaren Jackson Jr.'),
 ('rodriquez-wright-jason-wexler', 'Rodriquez Wright with Memphis Grizzlies president Jason Wexler', 'With Jason Wexler'),
 ('rodriquez-wright-nicole-ari-parker', 'Rodriquez Wright with actress Nicole Ari Parker', 'With Nicole Ari Parker'),
]
def _press_body():
    figs = ''.join(f'<figure><a href="/press/{f}.jpg"><img src="/press/{f}.jpg" alt="{esc(a)}" loading="lazy"></a><figcaption>{esc(c)}</figcaption></figure>' for f, a, c in PRESS)
    ld = {"@context": "https://schema.org", "@type": "ImageGallery", "name": "Rodriquez Wright press photos", "url": SITE + '/press/',
          "about": {"@id": PERSON},
          "associatedMedia": [{"@type": "ImageObject", "contentUrl": f"{SITE}/press/{f}.jpg", "name": a, "caption": a,
                               "about": {"@id": PERSON}, "creditText": "Leo Operations", "creator": {"@type": "Organization", "name": "Leo Operations"},
                               "copyrightNotice": "Leo Operations", "license": SITE + '/press/', "acquireLicensePage": SITE + '/press/'} for f, a, c in PRESS]}
    return f"""
<p><strong>Rodriquez Wright</strong> (Rodriquez Wright II, known as Rod Wright) is a political strategist, the founder of <a href="https://leooperations.com/">Leo Operations</a>, the founder and editor-in-chief of <a href="https://www.washingtondcmagazine.com/">Washington DC Magazine</a> and the recording artist Rod212. He is based in Nashville and works in Washington and nationwide.</p>
<p>These are the official photos of Rodriquez Wright for press, event programs and publications. Each opens at full size. Please credit <strong>Leo Operations</strong>.</p>
<div class="ph-grid press-grid">{figs}</div>
<h2>Short <em>bio</em></h2>
<p>Rodriquez Wright II is a political strategist, publisher and recording artist. He founded Leo Operations, a national field, media and creative firm, in 2019, and he is the founder and editor-in-chief of Washington DC Magazine. He has worked on campaigns since 2012, including as Tennessee state organizing director for Michael Bloomberg's 2020 presidential campaign, and he has photographed more than 1,000 events. He records as Rod212.</p>
<h2>Not to be <em>confused</em></h2>
<p>Rodriquez Wright II of Nashville and Washington is not connected to any other person who shares the name Rodriquez Wright. The only official sources for him are this site, <a href="https://leooperations.com/team/rodriquez-wright-ii/">Leo Operations</a> and <a href="https://www.washingtondcmagazine.com/author/rod/">Washington DC Magazine</a>.</p>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
"""
urls.append(page('press', 'Rodriquez Wright | Official Press Photos and Bio',
  'Official press photos and bio of Rodriquez Wright (Rodriquez Wright II), political strategist, founder of Leo Operations and editor-in-chief of Washington DC Magazine.',
  'Press', 'Rodriquez <em>Wright</em>', 'Official photos and a short bio for press, programs and publications.',
  'img/rw-press-suit.jpg', 'Rodriquez Wright in a black suit', _press_body(), [LEO, WDCM, ('Wikimedia Commons: Rodriquez Wright II', 'https://commons.wikimedia.org/wiki/Category:Rodriquez_Wright_II')], 'ImageGallery'))

import subprocess, datetime
def lastmod(u):
    # Date of the last commit that changed this page; today if it has uncommitted changes.
    f = u.replace(SITE + '/', '') + 'index.html'
    if subprocess.run(['git', 'diff', '--quiet', 'HEAD', '--', f]).returncode or not subprocess.run(['git', 'ls-files', f], capture_output=True, text=True).stdout.strip():
        return datetime.date.today().isoformat()
    return subprocess.run(['git', 'log', '-1', '--format=%cs', '--', f], capture_output=True, text=True).stdout.strip() or datetime.date.today().isoformat()
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">']
def _imgs(u):
    return ''.join(f'<image:image><image:loc>{SITE}/press/{f}.jpg</image:loc></image:image>' for f, a, c in PRESS) if u.endswith('/press/') else ''
sm += [f'  <url><loc>{u}</loc><lastmod>{lastmod(u)}</lastmod>{_imgs(u)}</url>' for u in [SITE + '/'] + urls]
sm += ['</urlset>']
open('sitemap.xml', 'w').write('\n'.join(sm) + '\n')
print('\n'.join(urls))

import glob, face_fix
for _p in glob.glob("*/index.html"):
    if _p.split("/")[0] in ("archive","cbc","dcchamber","ig","media","photos","work","img","data","share","_src","_seo","_motion"): continue
    _h=open(_p).read(); _n=face_fix.fix_html(_h)
    if _n!=_h: open(_p,"w").write(_n)
