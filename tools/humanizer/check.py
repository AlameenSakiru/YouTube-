"""Does a text sound like a person? Run it on every script, description, pinned comment and page before the owner sees it.

    python3 tools/humanizer/check.py video-19/voiceover-sections.json video-19/upload.md some.txt
    python3 tools/humanizer/check.py --facts OLD.txt NEW.txt      # after a rewrite: did a number, name, link or quote get lost?

1. The word checker (patterns.js, from conorbronsdon/avoid-ai-writing, MIT): 0 is clean, 100 is obvious AI text.
2. Our own habits: things a word checker cannot see. The limits come from our calmer scripts (videos 12, 15, 16, 18).
3. For a script: phrases that already stand in two or more earlier films.
Then read the text aloud with the rules in .claude/skills/humanizer/SKILL.md (blader/humanizer, MIT). The numbers only say where to look.
This is about good writing. It hides nothing: the AI labels and "Altered content: Yes" stay."""
import collections, glob, json, os, re, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(H))
NODE = "const fs=require('fs'),A=require(%r),V=require(%r);const a=JSON.parse(fs.readFileSync(0,'utf8'));console.log(JSON.stringify(a.facts?V.validate(a.old,a.new):a.texts.map(t=>{const r=A.analyzeText(t);return{score:r.score,label:r.label,issues:r.issues.map(i=>[i.type,String(i.text||'').slice(0,120)])}})))" % (H + '/patterns.js', H + '/validate.js')


def node(x): return json.loads(subprocess.run(['node', '-e', NODE], input=json.dumps(x), capture_output=True, text=True, check=True).stdout)


def paragraphs(f):
    t = open(f, encoding='utf8').read()
    if f.endswith('.json'):
        d = json.loads(t); out = []
        for s in d['sections'] if isinstance(d, dict) else d:
            p = s.get('paras') or s.get('paragraphs') or s.get('text') or []; out += [x if isinstance(x, str) else x.get('text', '') for x in (p if isinstance(p, list) else [p])]
        return [p for p in out if p]
    if os.path.basename(f) == 'upload.md':          # only what viewers read: the description and the pinned comment
        t = '\n'.join(m for m in re.findall(r'(?ms)^## (?:Description|Pinned comment).*?```\n(.*?)\n```', t))
    skip, out = False, []
    for l in t.split('\n'):
        s = l.strip()
        if re.match(r'(sources?|chapters|watch next|photographs|pictures and data)\b.*$', s, re.I) and len(s) < 40: skip = True
        elif skip and re.match(r'(How |🗺|The |Our |We |In )', s) and len(s) > 90: skip = False
        if s and not skip and not re.match(r'\d{1,2}:\d\d |#\w', s): out.append(re.sub(r'https?://\S+', '', s))
    return out


def sents(p):          # a full stop after "No.", "Co.", "St.", "U.S." or an initial ("Henry B. Smith") does not end a sentence
    p = re.sub(r'\b(No|Co|St|Ste|Mr|Mrs|Dr|Lt|Capt|Jr|vs|U\.S|[A-Z])\.(?=\s)', r'\1<dot>', p.replace('’', "'"))
    return [s.replace('<dot>', '.') for s in re.split(r'(?<=[.!?…])["”]?\s+', p) if s.strip()]


SHAPES = [
    ('says what it is not first', 2, r"\b(?:is|was|are|were|does|did|do|has|have|had|could|would|will|can)(?:n't| not)\b[^.!?\n]{2,90}[.!?;,] (?:It|She|He|They|This|That|But|Instead)(?:'s| is| was| are| were|'re)?\b|(?:^|[.!?] )Not (?:just |only |because |by |from |with |in |a |an |the |on |as )[^.!?\n]{1,70}[.!?]"),
    ('announces the next line', 1, r"\b(?:here's|here is) (?:the (?:thing|strange|odd|part|problem|twist|catch|question)|what|where|how|why|something)[^.!?\n]{0,60}|there's (?:just |only )?one (?:problem|catch|thing)|but there was one|what happened next|then came the|(?:two|three|a few) honest|to be honest|one more (?:surprise|scare|change|twist|thing|puzzle|question)|(?:the )?strange(?:st)? (?:part|thing|twist)|hold on to (?:it|that)|(?:But|Now|So) look at"),
    ('gives the viewer orders', 4, r"(?:^|[.!?] )(?:Remember|Hold on to|Keep that|Look at|Look closely|Imagine|Picture|Watch|Think about|Now look|Listen)\b[^.!?\n]{0,60}"),
    ('No this. No that.', 0, r"\bNo [^.!?\n]{1,40}[.!?] No [^.!?\n]{1,40}[.!?]"),
    ('three questions in a row', 0, r"[^.!?\n]+\? [^.!?\n]+\? [^.!?\n]+\?"),
    ('big mystery words', 1, r"nobody knows|no one knows|never know|still a mystery|not what anyone expected|only the beginning|changed everything|lost forever"),
    ('dots or dashes as drama', 2, r"\.\.\.|…|\s[—–]\s|—"),
]


def earlier(f):
    m = re.search(r'video-(\d+)', os.path.abspath(f)); n = int(m[1]) if m else 0; seen = collections.defaultdict(set)
    for g in glob.glob(R + '/video-*/voiceover-sections.json'):
        k = int(re.search(r'video-(\d+)', g)[1])
        if 0 < k < n:
            w = re.sub(r"[^a-z' ]", ' ', ' '.join(paragraphs(g)).lower().replace('’', "'")).split()
            for i in range(len(w) - 4): seen[tuple(w[i:i + 5])].add(k)
    return seen


def main(files):
    P = [paragraphs(f) for f in files]; W = node({'texts': ['\n\n'.join(p) for p in P]})
    for f, p, r in zip(files, P, W):
        t = '\n'.join(p).replace('’', "'"); S = [s for x in p for s in sents(x)]; n = len(t.split()); L = [len(s.split()) for s in S]; print('\n== %s | %d words | AI score %d (%s)' % (f, n, r['score'], r['label']))
        for a, b in r['issues']: print('   word checker: %s: %s' % (a, b))
        k = max(1, n / 3000); short = [s for s, l in zip(S, L) if l <= 4]; long = [x for x in p if len(sents(x)) >= 3]; close = [sents(x)[-1] for x in long if len(sents(x)[-1].split()) <= 6]
        same = [S[i] for i in range(len(S) - 2) if len({re.sub(r"\W", '', S[i + j].split()[0]).lower() for j in range(3)}) == 1]
        def say(name, got, limit, ex): print('   %-4s %-34s %3d (limit %d)%s' % ('OK' if got <= limit else 'LOOK', name, got, limit, '' if got <= limit else ': ' + ' | '.join(x.strip()[:70] for x in ex[:6])))
        if len(S) >= 8:
            say('sentences of 1 to 4 words', len(short), round(.08 * len(S)), short); say('paragraphs that end on a punch line', len(close), max(1, round(len(long) / 6)), close); say('three sentences with the same start', len(same), round(2 * k), same)
        if len(p) >= 20:
            link = [x for x in p if re.match(r'(And|But|So)\b', x)]; quote = [x[-70:] for x in p if re.search(r'["”][.!?]?$', x.strip())]; first = re.findall(r'[^.!?\n]+\?', ' '.join(t.split()[:260]))
            say('paragraphs that open And, But, So', len(link), round(.08 * len(p)), link); say('paragraphs that end on a quotation', len(quote), round(.05 * len(p)), quote); say('questions in the opening', len(first), 1, first)
        for name, lim, rx in SHAPES:
            m = [x[0] for x in re.finditer('(' + rx + ')', t, re.M)]; say(name, len(m), round(lim * k) if n > 1500 else min(lim, 1), m)
        if f.endswith('.json') and n > 1500:
            e = earlier(f); w = re.sub(r"[^a-z' ]", ' ', t.lower()).split(); rep = collections.OrderedDict((' '.join(w[i:i + 5]), sorted(e[tuple(w[i:i + 5])])) for i in range(len(w) - 4) if len(e.get(tuple(w[i:i + 5]), ())) >= 2)
            print('   phrases that stand in two or more earlier films: %d' % len(rep)); [print('      %s  (videos %s)' % (a, ', '.join(map(str, b)))) for a, b in list(rep.items())[:12]]


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['--facts']:
        r = node({'facts': 1, 'old': open(a[1], encoding='utf8').read(), 'new': open(a[2], encoding='utf8').read()}); print('OK, nothing lost' if r['ok'] else 'LOST OR CHANGED'); [print('  ', e.get('message', e)) for e in r['errors'] + r['warnings']]
    elif a: main(a)
    else: print(__doc__)
