import json, re, subprocess, time, os
OUT = '/home/user/YouTube-/video-12/footage/newspapers/alto'
meta = json.load(open('dl/np-meta.json'))
for name, m in meta.items():
    f = os.path.join(OUT, name + '.xml')
    if os.path.exists(f) and os.path.getsize(f) > 1000: continue
    # image url .../service:ndnp:ct:batch_ct_genesis_ver01:data:sn82014519:00414219743:1927021501:0790/full/...
    svc = m['image'].split('/image-services/iiif/')[1].split('/')[0]
    parts = svc.split(':')[1:]   # ndnp, ct, batch..., data, lccn, reel, date, seq
    url = 'https://tile.loc.gov/storage-services/service/' + '/'.join(parts) + '.xml'
    subprocess.run(['curl', '-sS', '-m', '120', url, '-o', f])
    print(name, os.path.getsize(f), flush=True); time.sleep(3)
