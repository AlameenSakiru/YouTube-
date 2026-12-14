import json, re, subprocess, time, os, sys
OUT = '/home/user/YouTube-/video-12/footage/newspapers'
PAGES = [
 ('sn82014519', '1927-02-15', 16, 'new-britain-herald-1927-02-15-p16-wirephoto', 100),
 ('sn83045462', '1929-11-04', 2, 'evening-star-1929-11-04-p2-marquette-photo', 100),
 ('sn85042243', '1926-12-03', 1, 'bismarck-tribune-1926-12-03-p1', 50),
 ('sn85042243', '1926-12-06', 6, 'bismarck-tribune-1926-12-06-p6', 50),
 ('sn85042243', '1926-11-27', 3, 'bismarck-tribune-1926-11-27-p3-chrysler-ad', 50),
 ('sn82014248', '1926-08-31', 11, 'kennebec-journal-1926-08-31-p11-chrysler-ad', 50),
 ('sn83045462', '1926-12-05', 25, 'evening-star-1926-12-05-p25', 50),
 ('sn83045293', '1926-12-03', 8, 'milwaukee-leader-1926-12-03-p8', 50),
 ('sn83045293', '1926-12-06', 1, 'milwaukee-leader-1926-12-06-p1', 50),
 ('sn84026749', '1926-12-03', 22, 'washington-times-1926-12-03-p22', 50),
 ('sn83045462', '1927-02-28', 11, 'evening-star-1927-02-28-p11', 50),
 ('sn83045462', '1927-03-06', 19, 'evening-star-1927-03-06-p19', 50),
 ('sn82014519', '1928-06-15', 21, 'new-britain-herald-1928-06-15-p21', 50),
 ('sn84026749', '1929-10-02', 12, 'washington-times-1929-10-02-p12-nash', 50),
 ('sn83045462', '1929-10-31', 1, 'evening-star-1929-10-31-p1', 50),
 ('sn83045293', '1929-10-31', 1, 'milwaukee-leader-1929-10-31-p1', 50),
 ('sn83045293', '1929-11-01', 1, 'milwaukee-leader-1929-11-01-p1', 50),
 ('sn83045293', '1929-11-01', 3, 'milwaukee-leader-1929-11-01-p3', 50),
 ('sn83045293', '1929-11-02', 1, 'milwaukee-leader-1929-11-02-p1', 50),
 ('sn83045293', '1929-11-23', 2, 'milwaukee-leader-1929-11-23-p2', 50),
 ('sn83030214', '1909-08-23', 6, 'new-york-tribune-1909-08-23-p6', 50),
]
meta = {}
for lccn, date, sp, name, pct in PAGES:
    f = os.path.join(OUT, name + '.jpg')
    page = 'https://www.loc.gov/resource/%s/%s/ed-1/?sp=%d' % (lccn, date, sp)
    if os.path.exists(f) and os.path.getsize(f) > 100000:
        print('have', name); continue
    for attempt in range(3):
        r = subprocess.run(['curl', '-sS', '-m', '60', page + '&fo=json'], capture_output=True).stdout.decode('utf-8', 'replace')
        svc = re.findall(r'(https://tile\.loc\.gov/image-services/iiif/[^"/]+)/info\.json', r)
        if svc: break
        time.sleep(15)
    if not svc:
        print('FAILED', name); continue
    url = svc[0] + '/full/pct:%d/0/default.jpg' % pct
    subprocess.run(['curl', '-sS', '-m', '300', url, '-o', f])
    sz = subprocess.run(['python3', '-c', 'from PIL import Image;import sys;print(Image.open(sys.argv[1]).size)', f], capture_output=True, text=True).stdout.strip()
    meta[name] = dict(page=page, image=url, size=sz)
    print(name, sz, flush=True)
    time.sleep(6)
old = json.load(open('dl/np-meta.json')) if os.path.exists('dl/np-meta.json') else {}
old.update(meta); json.dump(old, open('dl/np-meta.json', 'w'), indent=1)
