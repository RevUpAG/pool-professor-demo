#!/usr/bin/env python3
"""proposal.html -> index.html + es/index.html (the RevUp proposal), src.html + img/ -> site/index.html + site/es/index.html (the website, one self-contained file each).
Fails if a phone, email, anchor or service name is wrong, or if any visible text has no Spanish in es.py."""
import base64, html, json, pathlib, re
from es import ES, KEEP
here = pathlib.Path(__file__).parent
h = (here / 'src.html').read_text(encoding='utf8')

tels = set(re.findall(r'(?:tel|sms):(\+\d+)', h)) | {re.search(r"TEL = '(\+\d+)'", h).group(1)}
assert tels == {'+18503207777'}, tels
mails = set(re.findall(r'mailto:([\w.+-]+@[\w.-]+)', h)) | {re.search(r"MAIL = '([^']+)'", h).group(1)}
assert mails == {'tallypoolprofessor@gmail.com'}, mails
assert 'wa.me' not in h, 'no WhatsApp number confirmed'
assert '320-1214' not in h, 'use the website/Facebook number only'
assert h.count('src="img/logo.png"') == 3, 'their own logo: header, about, footer'
assert not re.search(r'<a [^>]*href="https?://(www\.)?tallypoolprofessor\.com', h), 'demo must not send visitors to the old site'
json.loads(re.search(r'ld\+json">(.*?)</script>', h, re.S).group(1))
ids = set(re.findall(r'\bid="([^"]+)"', h))
bad = [a for a in re.findall(r'href="#([^"]+)"', h) if a not in ids]
assert not bad, bad
svc = set(re.findall(r'name="svc" value="([^"]+)"', h)); links = set(re.findall(r'data-svc="([^"]+)"', h))
assert links <= svc and 'New pool' in svc, links - svc
og = re.search(r'og:image" content="[^"]+/([^"/]+)"', h).group(1)
if not (here / og).exists(): print('WARNING: share image', og, 'missing')

MIME = {'.png': 'image/png', '.jpg': 'image/jpeg'}
def inline(m):
    f = here / 'img' / m.group(2)
    return f'{m.group(1)}="data:{MIME[f.suffix]};base64,{base64.b64encode(f.read_bytes()).decode()}"'

# ---- Spanish: every visible text, alt, label, placeholder and description needs an entry in es.py
missing = {}
def tr(t):
    k = re.sub(r'\s+', ' ', html.unescape(t)).strip()
    if not re.search(r'[A-Za-z]', k) or k in KEEP: return t
    out = ES.get(k)
    if out is None: missing[k] = ''; return t
    lead, tail = re.match(r'^\s*', t).group(0), re.search(r'\s*$', t).group(0)
    return lead + html.escape(out, quote=False) + tail
ATTR = r'\b(alt|aria-label|placeholder|title|data-w|data-c)="([^"]*)"'
def spanish(pg):
    parts = re.split(r'(<script\b.*?</script>|<style\b.*?</style>|<[^>]+>)', pg, flags=re.S)
    for i, p in enumerate(parts):
        if not p or p.startswith('<script') or p.startswith('<style'): continue
        if p.startswith('<'):
            p = re.sub(ATTR, lambda m: f'{m.group(1)}="{html.escape(html.unescape(tr(m.group(2))))}"', p)
            if re.match(r'<meta\b', p) and re.search(r'(name="description"|property="og:(title|description|image:alt)")', p):
                p = re.sub(r'content="([^"]*)"', lambda m: f'content="{html.escape(html.unescape(tr(m.group(1))))}"', p)
            parts[i] = p
        else:
            parts[i] = tr(p)
    return ''.join(parts).replace('<html lang="en">', '<html lang="es">').replace('content="en_US"', 'content="es_US"')
SW_EN = '<a class="lang" href="es/" hreflang="es" lang="es" aria-label="Ver en español">ES</a>'
SW_ES = '<a class="lang" href="../" hreflang="en" lang="en" aria-label="View in English">EN</a>'

# ---- the website, English and Spanish
assert h.count(SW_EN) == 1
pages = {'site/index.html': h, 'site/es/index.html': spanish(h).replace(SW_EN, SW_ES)}

# ---- the proposal. Each "before" was checked on tallypoolprofessor.com on a phone, December 2, 2026
ROWS = [('Photos', 'Sample and stock images', 'Your own pools, from your Facebook'),
        ('Free 3D design', 'A form: name, phone and service', 'Visitors design shape, size, build and extras first; the idea arrives with the request'),
        ('Green pool cleanup', 'A line in the services list', 'Your real pool going from green to clear'),
        ('Ways to reach you', 'Call or the form', 'Call, text or a ready-to-send email'),
        ('Languages', 'English only', 'English and Spanish')]
X = '<svg viewBox="0 0 18 18" aria-hidden="true"><path d="m4 4 10 10M14 4 4 14"/></svg>'
V = '<svg viewBox="0 0 18 18" aria-hidden="true"><path d="m3.5 9.5 3.5 3.5 7.5-8"/></svg>'
rows = '\n          '.join(f'<div class="row"><h3>{f}</h3><div class="was">{X}<span><span class="sr">Before: </span>{a}</span></div><div class="now">{V}<span><span class="sr">Now: </span>{n}</span></div></div>' for f, a, n in ROWS)
prop = (here / 'proposal.html').read_text(encoding='utf8').replace('{{rows}}', rows)
assert '{{' not in prop and 'href="site/"' in prop and prop.count(SW_EN) == 1
for a in re.findall(r'href="#([^"]+)"', prop): assert f'id="{a}"' in prop, a
for f in re.findall(r'(?:src|href)="((?:p/|img/)[^"]+)"', prop) + re.findall(r'url\((p/[^)]+)\)', prop): assert (here / f).exists(), f
pes = spanish(prop).replace(SW_EN, SW_ES).replace('href="site/"', 'href="../site/es/"')
pes = re.sub(r'((?:src|href)=")((?:p|img)/)', r'\1../\2', pes); pes = re.sub(r'url\((p/)', r'url(../\1', pes)
pages['index.html'] = prop; pages['es/index.html'] = pes

if missing:
    (here / 'es-missing.txt').write_text('\n'.join(missing), encoding='utf8')
    raise SystemExit(f'{len(missing)} texts have no Spanish yet (listed in es-missing.txt, add them to es.py)')
(here / 'es-missing.txt').unlink(missing_ok=True)
for f, pg in pages.items():
    if f.startswith('site/'): pg = re.sub(r'\b(src|href)="img/([^"]+)"', inline, pg); assert '"img/' not in pg, 'image left outside the file'
    (here / f).parent.mkdir(parents=True, exist_ok=True); (here / f).write_text(pg, encoding='utf8')
    print(f, round(len(pg) / 1024), 'KB')
