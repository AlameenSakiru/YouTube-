"""What works right now for channels like ours? Films of the last 60 days (at least 3 days old), channels of 500 to 20,000 subscribers, hits and misses together."""
import json,re,statistics as st,datetime as D,csv,glob
B='/tmp/claude-0/s/729602691736/scratchpad/'; F=json.load(open(B+'model/feeds-27.json')); R={x['c']:x for x in json.load(open(B+'model/rank.json'))}; H=json.load(open(B+'r19/ch_have.json')); NOW=D.datetime(2026,12,27,5,35,tzinfo=D.timezone.utc); seen={}
SUB={c:R[c]['subs'] for c in R}; SUB.update({c:h['subs'] for c,h in H.items() if c not in SUB and h.get('subs')})
for c,L in F.items():
    s=SUB.get(c)
    if not s: continue
    v=[x[3] for x in L if (NOW-D.datetime.fromisoformat(x[1])).days>=5]; med=st.median(v) if len(v)>=4 else None
    for i,p,t,n,short in L:
        a=(NOW-D.datetime.fromisoformat(p)).total_seconds()/86400
        if not short: seen[i]=dict(id=i,t=t,v=n,a=a,s=s,c=c,m=med)
# films found by search on 24 and 25 December (with subscribers)
for f in glob.glob(B+'v18r/ships_pool.json'):
    for x in json.load(open(f)):
        if x['id'] not in seen and (x['secs'] or 0)>=420 and x.get('subs'): seen[x['id']]=dict(id=x['id'],t=x['title'],v=x['views'],a=x['days'] or 0,s=x['subs'],c=x['channel_id'],m=x.get('med'))
for k,L in json.load(open(B+'v18r/topics.json')).items():
    for x in L:
        if x['id'] not in seen and (x['secs'] or 0)>=420 and x.get('subs'): seen[x['id']]=dict(id=x['id'],t=x['title'],v=x['views'],a=x['days'] or 0,s=x['subs'],c=x['channel_id'],m=x.get('med'))
ALL=list(seen.values()); W=[x for x in ALL if 3<=x['a']<=60 and 500<=x['s']<=20000]
T={'drained / without water':r'\bdrain(ed|ing)?\b|without water|if .* (dried|emptied)|ran dry','at the bottom of (a lake, a river)':r'bottom of|on the bottom|lake ?bed|under(neath)? (the )?(lake|water|river)','Great Lakes or one of the five':r'great lakes|lake (superior|michigan|huron|erie|ontario)|mackinac|detroit river|st\.? clair','Lake Superior':r'lake superior','Lake Michigan':r'lake michigan','Mackinac':r'mackinac','Edmund Fitzgerald':r'fitzgerald','real time / last minutes / reconstruction':r'real[- ]time|last \d+ (minutes|hours|seconds)|final \d+ (minutes|hours)|3d reconstruction|minute by minute|final (hours|minutes)','shipwreck':r'shipwreck|\bwreck\b|sunken','inside a wreck / a ship':r"what'?s (left )?inside|inside the (wreck|ship|uss|ss|hms|edmund|titanic)",'looks like today / now':r'looks? like (today|now)|today\b.*(feet|deep)','a mystery nobody can explain':r'mystery|unexplained|no ?(body|one) can explain|vanished','abandoned':r'abandoned','bridge':r'\bbridge\b','tunnel':r'tunnel','why nobody lives / is allowed':r'why (no ?(body|one)|nobody)|off[- ]limits|forbidden','maps / what a map shows':r'\bmaps?\b','every / ranked / list':r'^every |ranked|^\d+ ','dam / reservoir / town under water':r'\bdam\b|reservoir|drowned|underwater town|town under|flooded town'}
def row(n,L):
    v=[x['v'] for x in L]; r=[x['v']/x['m'] for x in L if x['m']]
    if len(v)>=4: print(f"{n:44s} {len(v):4d} films | {100*sum(k>=10000 for k in v)/len(v):3.0f}% over 10k | {100*sum(k>=50000 for k in v)/len(v):3.0f}% over 50k | {sum(k>=100000 for k in v):2d} over 100k | middle {int(st.median(v)):>7,} | 5 x normal {100*sum(k>=5 for k in r)/max(1,len(r)):3.0f}%")
if __name__=='__main__':
    print(len(ALL),'films,',len(W),'in the window, channels',len({x['c'] for x in W})); row('ALL',W)
    for n,p in T.items(): row(n,[x for x in W if re.search(p,x['t'],re.I)])
