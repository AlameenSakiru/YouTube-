"""Puts video-21/upload.md together: chapter times from the finished timeline, description, tags, card, end screen, pinned comment.
    python3 video-21/upload/make_upload.py"""
import json, os
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); V = os.path.join(R, 'video-21'); U = os.path.join(V, 'upload'); tl = json.load(open(os.path.join(V, 'build', 'timeline.json'))); mm = lambda t: '%d:%02d' % (t // 60, int(t % 60))
N = ['Seven windows: HMS Ontario, 1780', 'A museum with six rooms', 'Room one: the Tom Boy, Lake Superior', 'Room two: the Walter B. Allen, Lake Michigan', 'Room three: the Cornelia B. Windiate, Lake Huron', 'Room four: the ship that was arrested, Lake Erie', 'Room five: Ned Myers and two warships of 1813', 'Room six: the secret of HMS Ontario', 'The empty stand: the Alvin Clark']
T = [0.0] + [s['start'] - 2.9 for s in tl['sections'][1:]]; ch = '\n'.join('%s %s' % (mm(t), n) for t, n in zip(T, N)); d = open(os.path.join(U, 'description-top.txt'), encoding='utf8').read().replace('@@CHAPTERS@@', ch).strip(); tags = open(os.path.join(U, 'tags.txt')).read().strip(); L = [t.strip() for t in tags.split(',')]; nt = len(','.join(L)) + 2 * sum(' ' in t for t in L)
at = next(s for s in tl['shots'] if s['desc'].startswith('atlas')); e = next(s for s in tl['shots'] if s['desc'].startswith('end')); assert len(d) <= 5000 and nt <= 500 and 'wikipedia' not in d.lower(), (len(d), nt)
open(os.path.join(V, 'upload.md'), 'w', encoding='utf8').write(f'''# Video 21 upload details

Length {mm(tl['end'])} with the 20-second end screen. **Altered content: Yes** (AI voice, paintings and model scenes).

## Title

Great Lakes Shipwrecks So Perfect Nobody Is Allowed to Touch Them

Second title for A/B Testing (the owner's, 31 December; not in the first 24 hours): Why These Great Lakes Shipwrecks Are So Closely Guarded

Third, if needed: Seven Perfect Ships Lie in the Great Lakes. Nobody Is Allowed to Touch Them

Why: `research/video-21/title-30-dec.md`.

## Thumbnails (both in A/B Testing)

1. **`video-21/thumbnails/thumb-3-sank-in-1780-owner.jpg`**: SANK IN 1780, the owner's own picture (31 December): the stern of HMS Ontario with seven windows, two of them unbroken (her finders saw it). A thin third mast was taken out, because she had two. Earlier version: `thumb-1-since-1780.jpg`.
2. `video-21/thumbnails/thumb-2-do-not-touch.jpg`: the brass sign under the mussels. There is no such sign in the lake; the picture is labelled ILLUSTRATION, like the museum in the film.

Number 2 is made from the owner's painting by `video-21/thumbnails/make_thumbs.py`. No other film of the channel has a stern, a window or a sign on its picture.

## Description ({len(d)} characters)

```
{d}
```

## Tags ({nt} of 500)

{tags}

Every one of them is typed by people (227 beginnings asked on 31 December, and the first films for 14 phrases: `research/video-21/tags-31-dec.md`); "great lakes ship wrecks" is the common spelling mistake.

## Card (only one)

Link, https://greatlakesfiles.gumroad.com/l/shipwreck-atlas, at **{mm(at['T'] + 12.3)}**. Title: "Great Lakes Shipwreck Atlas". Message: "The Atlas in this film". Teaser: "Her empty ring on the map".

## End screen: {mm(e['T'])} to {mm(tl['end'])}

Left frame: We Drained Lake Michigan's Green Bay (video 20). Right frame: A Ship From 1894, Perfectly Preserved at the Bottom of Lake Huron (video 10). Subscribe button: lower middle.

## Subtitles

`video-21/subtitles-en.srt` (English, United States).

## Pinned comment

```
If you'd been the judge, who would have got the ship with no name: the company that found her, or the state of New York?

And in case somebody has it at home: one of the three stars of the Walter B. Allen is still missing, about eight inches wide.

HMS Ontario's page and the wall map are in our Atlas: https://greatlakesfiles.gumroad.com/l/shipwreck-atlas
```
'''); print(ch); print(len(d), 'characters,', nt, 'of 500 for the tags')
