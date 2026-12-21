import json, os, re, sys, time, urllib.request, urllib.parse
from datetime import datetime, timezone
from xml.etree import ElementTree as ET

HOSTS = """www.gufx.xyz www.berw.xyz www.cujc.xyz www.wavm.xyz www.woqq.xyz age aitools androidhelp appliancerepair audio base64 bikerepair bmi bookorder caravanwater carcare carrepair case color consumerrights currency dashcam date doviz editor exif fishkeeping foodsafety gold guides homerepair homesecurity homewifi image jpg2pdf kalima kripto leisurebattery loan maintenanceschedule masar motorcycle ocr password percent potgarden saati smallstorage stainguide tip tools units usworkrights video waterquality wbcompare windowsupdate wordcount""".split()
STATE = os.environ.get('STATE_FILE', 'state.json')
UA = {'User-Agent': 'article-feeder/1.0'}


def get(url, data=None, timeout=25):
    return urllib.request.urlopen(urllib.request.Request(url, data=data, headers=UA), timeout=timeout).read().decode('utf-8', 'replace')


def parse(dt):
    dt = (dt or '').strip()
    for fmt in ('%Y-%m-%dT%H:%M:%S%z', '%Y-%m-%dT%H:%M:%S.%f%z', '%Y-%m-%dT%H:%M:%S', '%Y-%m-%d'):
        try:
            d = datetime.strptime(dt.replace('Z', '+0000'), fmt)
            return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    return None


TOOL_HOSTS = set('age audio base64 bmi case color currency date doviz editor exif image jpg2pdf kalima kripto gold masar ocr password percent saati smallstorage tip tools units video wbcompare wordcount bookorder altin'.split())
CHROME = re.compile(r'^/(about|contact|privacy|privacy-policy|terms|terms-of-use|cookies?|advertise|disclaimer|sitemap|feed|rss|search|login|topic|topics|archive|articles|category|tag|page)(/|$)', re.I)


def is_article(u):
    host = u.split('://', 1)[1].split('/', 1)[0].split('.')[0] if '://' in u else ''
    path = '/' + u.split('://', 1)[1].split('/', 1)[1] if '://' in u and '/' in u.split('://', 1)[1] else '/'
    path = path.split('?')[0]
    if host in TOOL_HOSTS:
        return False
    if path == '/':
        return False
    return not CHROME.match(path)


def all_urls():
    found = {}
    for h in HOSTS:
        try:
            xml = get(f'https://{h}.gufx.xyz/sitemap.xml')
            root = ET.fromstring(xml.encode('utf-8'))
        except Exception:
            continue
        for node in root.iter():
            if not node.tag.endswith('}url') and node.tag != 'url':
                continue
            loc = lm = None
            for child in node:
                if child.tag.endswith('}loc') or child.tag == 'loc':
                    loc = (child.text or '').strip()
                elif child.tag.endswith('}lastmod') or child.tag == 'lastmod':
                    lm = (child.text or '').strip()
            if loc:
                found[loc] = parse(lm) or datetime(2000, 1, 1, tzinfo=timezone.utc)
    return found


def title_of(url):
    try:
        html = get(url)
    except Exception:
        return None
    m = re.search(r'<title[^>]*>(.*?)</title>', html, re.S | re.I)
    if not m:
        return None
    return re.sub(r'\s+', ' ', m.group(1)).strip().split(' | ')[0].strip()


def send(token, chat, text):
    data = urllib.parse.urlencode({'chat_id': chat, 'text': text}).encode()
    return json.loads(get(f'https://api.telegram.org/bot{token}/sendMessage', data=data))


def main():
    token = os.environ.get('TELEGRAM_TOKEN')
    chat = os.environ.get('CHANNEL', '@plainenglishguides')
    limit = int(os.environ.get('MAX_POSTS', '10'))
    force = (os.environ.get('FORCE_URL') or '').strip()
    if force:
        if not token:
            print('no TELEGRAM_TOKEN'); return 1
        r = send(token, chat, f'{title_of(force) or force}\n{force}')
        print('forced', force, r.get('ok'), r.get('description'))
        if r.get('ok') and os.path.exists(STATE):
            seen = set(json.load(open(STATE))); seen.add(force)
            json.dump(sorted(seen), open(STATE, 'w'), indent=0)
        return 0 if r.get('ok') else 1
    urls = all_urls()
    if not os.path.exists(STATE):
        json.dump(sorted(urls), open(STATE, 'w'), indent=0)
        print(f'seeded {len(urls)} urls, nothing posted')
        return 0
    seen = set(json.load(open(STATE)))
    new = sorted(((d, u) for u, d in urls.items() if u not in seen and is_article(u)), reverse=True)
    if os.environ.get('DRY'):
        print('new', len(new))
        for d, u in new[:10]:
            print(' ', d.isoformat(), u)
        return 0
    if not token:
        print('no TELEGRAM_TOKEN'); return 1
    posted = 0
    last_host = ''
    try:
        last_host = json.load(open(os.environ.get('LASTHOST_FILE', 'last-host.json'))).get('host', '')
    except Exception:
        last_host = ''
    if new and last_host:
        alt = [x for x in new if x[1].split('://', 1)[1].split('/')[0] != last_host]
        if alt:
            new = alt + [x for x in new if x not in alt]
    for d, u in new:
        if posted >= limit:
            break
        text = f'{title_of(u) or u.rstrip("/").rsplit("/", 1)[-1].replace("-", " ")}\n{u}'
        try:
            r = send(token, chat, text)
            if r.get('ok'):
                seen.add(u); posted += 1
                try:
                    json.dump({'host': u.split('://', 1)[1].split('/')[0]}, open(os.environ.get('LASTHOST_FILE', 'last-host.json'), 'w'))
                except Exception:
                    pass
                time.sleep(2)
                print('posted', u)
            else:
                print('refused', u, r.get('description'))
        except Exception as e:
            print('failed', u, e)
    json.dump(sorted(seen), open(STATE, 'w'), indent=0)
    quiet_file = os.environ.get('QUIET_FILE', 'quiet-runs.json')
    try:
        quiet = int(json.load(open(quiet_file)))
    except Exception:
        quiet = 0
    quiet = 0 if posted else quiet + 1
    json.dump(quiet, open(quiet_file, 'w'))
    print(f'considered {len(urls)}, new {len(new)}, posted {posted}, state {len(seen)}, quiet runs {quiet}')
    if quiet >= int(os.environ.get('QUIET_LIMIT', '6')):
        print(f'NOTHING POSTED IN {quiet} CONSECUTIVE RUNS: the sitemaps were read but produced '
              'no new article URLs, so the article pipeline is not producing. Reporting as a failure.')
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
