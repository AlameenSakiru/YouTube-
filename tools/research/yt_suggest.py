"""YouTube's own search suggestions for many beginnings: what people really type. For tags and titles.

    python3 -I tools/research/yt_suggest.py OUT.json us < beginnings.txt        one beginning per line; us or ca

Good beginnings: the subject, the subject + every letter a-z, "how did the ...", "what happened to ...", common spelling mistakes.
A phrase counts more if it comes from many beginnings, early, and in the top 3. Two polite workers; stops at the first answer that isn't a list.
Only true phrases become tags: no "footage" when there is none, nothing about the dead, no song, no names of other channels."""
import sys,json,os,time,threading,subprocess,urllib.parse,concurrent.futures as cf
out,gl=sys.argv[1],sys.argv[2]; Q=[l.rstrip('\n') for l in sys.stdin if l.strip()]; R=json.load(open(out)) if os.path.exists(out) else {}; stop=threading.Event(); lock=threading.Lock()
def g(q):
    if stop.is_set() or f'{gl}|{q}' in R: return
    u='https://suggestqueries.google.com/complete/search?client=firefox&ds=yt&hl=en&gl='+gl+'&q='+urllib.parse.quote(q); r=subprocess.run(['curl','-s','-m','15','-A','research-script/1.0',u],capture_output=True).stdout
    try: s=json.loads(r.decode('latin1' if b'\xe9' in r else 'utf8','replace'))[1]
    except Exception: stop.set(); print('STOPPED at',q,r[:80]); return
    with lock: R[f'{gl}|{q}']=s
    time.sleep(.12)
with cf.ThreadPoolExecutor(2) as e: list(e.map(g,Q))
json.dump(R,open(out,'w'),ensure_ascii=False); print(len(Q),'asked,',len(R),'stored')
