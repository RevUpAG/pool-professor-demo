#!/usr/bin/env python3
"""src.html + img/ -> index.html, one self-contained file. Fails if a phone, email, anchor or service name is wrong."""
import base64, json, pathlib, re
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
out = re.sub(r'\b(src|href)="img/([^"]+)"', inline, h)
assert '"img/' not in out, 'image left outside the file'
(here / 'index.html').write_text(out, encoding='utf8')
print('index.html', round(len(out) / 1024), 'KB')
