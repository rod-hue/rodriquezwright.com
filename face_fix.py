"""Anchor every cropped <img> on the subject's face (data in _faces.json)."""
import json, re, sys
F = json.load(open('_faces.json'))
def pos_for(src):
    f = F.get(src.lstrip('/').split('?')[0])
    if not f or not f.get('b'): return None
    bs = sorted(f['b'], key=lambda b: b[2]*b[3], reverse=True); big = bs[0][2]*bs[0][3]
    k = [b for b in bs if b[2]*b[3] >= .4*big][:3]
    cx = round((min(b[0] for b in k)+max(b[0]+b[2] for b in k))/2*100)
    cy = round(max(0, (min(b[1] for b in k)+max(b[1]+b[3] for b in k))/2-.04)*100)
    return f'object-position:{cx}% {cy}%;transform-origin:{cx}% {cy}%'
def fix_html(h):
    def fix(m):
        tag = m.group(0); s = re.search(r'src="([^"]+)"', tag)
        p = pos_for(s.group(1)) if s else None
        if not p: return tag
        if 'style="' in tag:
            tag = re.sub(r'object-position:[^;"]*;?', '', tag); tag = re.sub(r'transform-origin:[^;"]*;?', '', tag)
            return tag.replace('style="', f'style="{p};', 1)
        return tag.replace('<img ', f'<img style="{p}" ', 1)
    return re.sub(r'<img [^>]+>', fix, h)
if __name__ == '__main__':
    for path in sys.argv[1:]:
        h = open(path).read(); n = fix_html(h)
        if n != h: open(path, 'w').write(n); print('fixed', path)
