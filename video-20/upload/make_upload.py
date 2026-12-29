"""Puts video-20/upload.md together: chapter times from the finished timeline, description, tags, card, end screen, pinned comment.
    python3 video-20/upload/make_upload.py [link of video 19]"""
import json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); V = os.path.join(R, 'video-20'); U = os.path.join(V, 'upload'); tl = json.load(open(os.path.join(V, 'build', 'timeline.json'))); mm = lambda t: '%d:%02d' % (t // 60, int(t % 60))
N = ['The net', 'Taking out the water', 'One gun: the Griffon, 1679', 'A river on the floor of the lake', "Death's Door", 'Three ships on one rock', 'A net between two masts: the Jennibel', 'The Egg Harbor Express, 1903', 'The Green Bay octopus', 'The night of the Peshtigo fire', 'The long night to the city', 'Five in the afternoon: the Alvin Clark', 'The Mystery Ship from Nineteen Fathoms', 'The week of the Moon: she comes up', 'What the air did', 'Putting the water back']
T = [0.0] + [s['start'] - 2.9 for s in tl['sections'][1:]]; ch = '\n'.join('%s %s' % (mm(t), n) for t, n in zip(T, N)); link = sys.argv[1] if len(sys.argv) > 1 else 'LINK OF VIDEO 19'
d = open(os.path.join(U, 'description-top.txt')).read().replace('@@CHAPTERS@@', ch).replace('@@LINK19@@', link).strip(); tags = open(os.path.join(U, 'tags.txt')).read().strip(); at = next(s for s in tl['shots'] if s['desc'].startswith('atlas')); br = next(s for s in tl['shots'] if s['cue'] == 'all that water had to'); e = tl['shots'][-1]
assert len(d) <= 5000 and len(tags) <= 500 and 'wikipedia' not in d.lower(), (len(d), len(tags))
open(os.path.join(V, 'upload.md'), 'w').write(f'''# Video 20 upload details

Length {mm(tl['end'])} with the 20-second end screen. **Altered content: Yes** (AI voice and paintings).

## Title

We Drained Lake Michigan's Green Bay. Here's What Was Hidden at the Bottom

Second title for A/B Testing (the owner's, 29 December): What's Hidden at the Bottom of Lake Michigan's Green Bay?

Spare: They Raised a Whole Ship From the Bottom of Lake Michigan. Where Is She?

Why (29 December): "Green Bay" alone means football to YouTube's search box; people type "Lake Michigan" with shipwrecks and "what's at the bottom of Lake Michigan". Of 218 films about drained places the titles with 61 to 75 characters did best (34% over 10,000 views, the others 18%), and so did "at the Bottom" (37% against 19%). "Shipwreck" in the title didn't help (11 films, 1 over 10,000). Numbers: `research/video-20/title-29-dec.md`.

## Thumbnails (both in A/B Testing)

1. **`video-20/thumbnails/thumb-4-still-loaded-owner.jpg`**: STILL LOADED, the owner's own picture (29 December): the Jennibel on the dry floor, the cordwood in clear light, the walker with the lantern; labelled. Used with both titles in the A/B test. Earlier versions: `thumb-3-still-loaded-closer.jpg`, `thumb-2-still-loaded.jpg`.
2. `video-20/thumbnails/thumb-1-what-cut-this.jpg`: WHAT CUT THIS?, the real river bed from NOAA's depths.

## Description ({len(d)} characters)

```
{d}
```

## Tags ({len(','.join(t.strip() for t in tags.split(','))) + 2 * sum(' ' in t.strip() for t in tags.split(','))} of 500)

{tags}

## Card (only one)

Link, https://greatlakesfiles.gumroad.com/l/shipwreck-atlas, at **{mm(at['T'] + 4)}**. Title: "Great Lakes Shipwreck Atlas". Message: "The Atlas in this film". Teaser: "The ship nobody ever found". The Griffon's page and the code are on the screen.

Left out on purpose on 29 December: a video card for the Mackinac film when the narrator names it ({mm(br['T'] + br['dur_final'] - 3)}). People should stay in the new film first; the end screen leads there. It can be added later.

## End screen: {mm(e['T'])} to {mm(tl['end'])}

Left frame: We Drained the Water Under the Mackinac Bridge. Right frame: Why the Edmund Fitzgerald Wreck Didn't Add Up. Subscribe button: lower middle.

## Pinned comment

```
If you ever stood on the deck of the Alvin Clark in Menominee, what do you remember?

The floor in this film is the real one, from NOAA's depths, only drawn deeper so that you can see it. The walk is about 77 miles.

The Griffon's page and the wall map are in our Atlas: https://greatlakesfiles.gumroad.com/l/shipwreck-atlas
```
'''); print(ch); print(len(d), 'characters')
