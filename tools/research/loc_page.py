#!/usr/bin/env python3
"""Read one old newspaper page from the Library of Congress (Chronicling America).

  python3 tools/research/loc_page.py LCCN YYYY-MM-DD PAGE "regex" [picture.jpg [percent]]

Prints the passages that match the regex, with the machine-read text round them, and
can save the page as a picture. Papers printed before 1929 are out of copyright in the US.
Example: loc_page.py sn83030214 1921-06-08 1 "Wilmette" tribune.jpg 40
"""
import json, re, subprocess, sys

def get(url, t=45):
    return subprocess.run(['curl', '-s', '-L', '-A', 'research-script/1.0', '--max-time', str(t), url], capture_output=True).stdout

def main():
    lccn, day, page, rx = sys.argv[1:5]
    url = f'https://www.loc.gov/resource/{lccn}/{day}/ed-1/?sp={page}'
    try:
        r = json.loads(get(url + '&fo=json').decode('utf8', 'replace')).get('resource') or {}
    except ValueError:
        sys.exit('no page: ' + url)
    src = r.get('fulltext_file')
    if not src:
        sys.exit('no text for this page: ' + url)
    t = get(src).decode('utf8', 'replace')
    try:
        t = ' '.join(str(v.get('full_text', '')) if isinstance(v, dict) else str(v) for v in json.loads(t).values())
    except ValueError:
        pass
    t = re.sub(r'\s+', ' ', t)
    print('##', url, len(t), 'characters')
    last = -9999
    for m in re.finditer(rx, t, re.I):
        if m.start() - last > 1300:
            print('>>', t[max(0, m.start() - 300):m.start() + 1800], '\n')
            last = m.start()
    if len(sys.argv) > 5:
        # the picture's name comes from the text file's path, not from r['image'] (that is always page 1)
        seg = re.search(r'segment=/(service/.+?)\.xml', src).group(1).replace('/', ':')
        pct = sys.argv[6] if len(sys.argv) > 6 else '40'
        open(sys.argv[5], 'wb').write(get(f'https://tile.loc.gov/image-services/iiif/{seg}/full/pct:{pct}/0/default.jpg', 90))
        print('saved', sys.argv[5])

main()
