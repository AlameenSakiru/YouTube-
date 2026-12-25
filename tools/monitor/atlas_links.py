"""Where is the Atlas link in each live description? Reads the channel's public feed (last 15 videos) and our own shop page.

    python3 -I tools/monitor/atlas_links.py
"""
import html, json, re, subprocess

FEED = 'https://www.youtube.com/feeds/videos.xml?channel_id=UC_sXYTwobEsuT4-k_RU9DzQ'
SHOP = 'https://greatlakesfiles.gumroad.com/l/shipwreck-atlas'


def get(u):
    return subprocess.run(['curl', '-s', '-L', '-A', 'research-script/1.0', '--max-time', '30', u], capture_output=True).stdout.decode('utf8', 'replace')


good = 0
for e in re.findall(r'<entry>.*?</entry>', get(FEED), re.S):
    g = lambda k: html.unescape((re.search(k, e, re.S) or [0, ''])[1])
    d = g(r'<media:description>(.*?)</media:description>'); i = d.find('greatlakesfiles.gumroad.com')
    ok = 0 <= i <= 110; good += ok
    print('%-4s link after %5s characters  %s' % ('OK' if ok else '-', i if i >= 0 else 'none', g(r'<title>(.*?)</title>')[:70]))
print(good, 'videos show the link without "more"')
m = re.search(r'data-page="([^"]+)"', get(SHOP))
if m:
    p = json.loads(html.unescape(m.group(1)))['props']['product']
    print('shop: %s | $%.2f | %d pictures | %s | "You\'ll get" %s | refund %s | ratings %d' % (p['name'][:70], p['price_cents'] / 100, len(p['covers']),
          str(p['file_summaries']['product'].get('count'))+' files, '+format(p['file_summaries']['product'].get('total_size') or 0,',')+' bytes', 'filled' if p.get('summary') else 'empty', 'set' if p.get('refund_policy') else 'empty', p['ratings']['count']))
