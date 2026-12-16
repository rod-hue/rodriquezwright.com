#!/usr/bin/env python3
"""Daily refresh of Rod's Washington DC Magazine stories.

Reads his author RSS feed, adds any new original features to
data/wdcm_articles.json, then rewrites the "Latest from the magazine"
list on the homepage and the story list on /writing/.
Automated items (Trending, DC Politics) are skipped.
Run from the repo root. Prints CHANGED when files were updated.
"""
import datetime, email.utils, html, json, re, sys, urllib.request
import xml.etree.ElementTree as ET

FEED = 'https://www.washingtondcmagazine.com/author/rod/rss/'
SKIP = {'Trending', 'DC Politics'}
NS = {'dc': 'http://purl.org/dc/elements/1.1/', 'media': 'http://search.yahoo.com/mrss/'}
DATA = 'data/wdcm_articles.json'


def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


def clean(t):
    t = html.unescape(re.sub(r'<[^>]+>', '', t or '')).strip()
    return re.sub(r'\s+', ' ', t)


ENDS = ('.', '!', '?', '"', '\u201d', '\u2019', "'", ')')


def full_excerpt(a):
    """The feed cuts summaries off mid-word; use the article's own meta description instead."""
    if a['excerpt'].rstrip().endswith(ENDS):
        return a['excerpt']
    try:
        req = urllib.request.Request(a['url'], headers={'User-Agent': 'rodriquezwright.com refresh'})
        page = urllib.request.urlopen(req, timeout=30).read().decode('utf-8', 'replace')
        m = re.search(r'<meta (?:name="description"|property="og:description") content="([^"]+)"', page)
        if m and len(clean(m.group(1))) >= 40:
            return clean(m.group(1))
    except Exception as e:
        print('could not fetch description for', a['url'], e)
    return a['excerpt']


def fetch():
    req = urllib.request.Request(FEED, headers={'User-Agent': 'rodriquezwright.com refresh'})
    root = ET.fromstring(urllib.request.urlopen(req, timeout=30).read())
    out = []
    for it in root.find('channel').findall('item'):
        cats = {c.text for c in it.findall('category')}
        if cats & SKIP or 'Rodriquez Wright' not in (it.findtext('dc:creator', '', NS)):
            continue
        img = it.find('media:content', NS)
        if img is None:
            continue
        d = email.utils.parsedate_to_datetime(it.findtext('pubDate')).date().isoformat()
        out.append({'title': clean(it.findtext('title')), 'url': it.findtext('link').strip(),
                    'date': d, 'excerpt': clean(it.findtext('description')), 'img': img.get('url')})
    return out


def main():
    arts = json.load(open(DATA))
    have = {a['url'] for a in arts}
    new = [a for a in fetch() if a['url'] not in have]
    fixed = 0
    for a in arts + new:
        e = full_excerpt(a)
        if e != a['excerpt']:
            a['excerpt'] = e
            fixed += 1
    if not new and not fixed:
        print('no new stories')
        return
    arts = sorted(arts + new, key=lambda a: a['date'], reverse=True)
    json.dump(arts, open(DATA, 'w'), indent=1, ensure_ascii=False)
    open(DATA, 'a').write('\n')

    # Homepage: six newest
    mg = ''
    for x in arts[:6]:
        d = datetime.date.fromisoformat(x['date']).strftime('%b %-d, %Y').replace(' 0', ' ')
        t = html.escape(x['title'], quote=False)
        mg += (f'  <a href="{x["url"]}" target="_blank" rel="noopener" data-img="{x["img"]}">'
               f'<img src="{x["img"]}" alt="" loading="lazy" width="96" height="64">'
               f'<time datetime="{x["date"]}">{d}</time><h3>{t}</h3><i aria-hidden="true">&#8599;</i></a>\n')
    home = open('index.html').read()
    pat = re.compile(r'(<div class="list"><h2 class="d">Latest from .*?</h2>\n)(.*?)(\n </div>)', re.S)
    if not pat.search(home):
        sys.exit('homepage magazine block not found')
    home = pat.sub(lambda m: m.group(1) + mg.rstrip() + m.group(3), home, count=1)
    open('index.html', 'w').write(home)

    # Writing page: full list + count
    items = ''.join(f'<article class="w-item"><span class="kick">{esc(a["date"][:4])} &middot; Washington DC Magazine</span>'
                    f'<h3><a href="{a["url"]}">{esc(a["title"])}</a></h3><p>{esc(a["excerpt"])}</p></article>' for a in arts)
    w = open('writing/index.html').read()
    w2 = re.sub(r'(<div class="w-list">).*?(</div>)', lambda m: m.group(1) + items + m.group(2), w, count=1, flags=re.S)
    w2 = re.sub(r'(<div class="facts"><div><b>)\d+(</b><span>bylined)', lambda m: f'{m.group(1)}{len(arts)}{m.group(2)}', w2, count=1)
    if w2 == w:
        sys.exit('writing list not found')
    open('writing/index.html', 'w').write(w2)
    print('CHANGED', len(new), 'new,', fixed, 'summaries fixed:', '; '.join(a['title'][:50] for a in new))


if __name__ == '__main__':
    main()
