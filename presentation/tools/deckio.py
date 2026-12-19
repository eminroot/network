"""Read the deck: order, style, font links, slide HTML with picture paths made absolute, and speaker notes."""
import html
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.abspath(os.path.join(HERE, '..', 'img'))


def load(root, strict=True):
    deck = json.load(open(os.path.join(root, 'project', 'deck.json'), encoding='utf-8'))
    css = open(os.path.join(root, 'project', 'deck.css'), encoding='utf-8').read()
    links = ''.join(f'<link rel="stylesheet" href="{f["href"]}">' for f in deck['faces'].values() if 'href' in f)
    url = 'file:///' + IMG.replace('\\', '/') + '/'
    secs, notes = [], []
    for sid in list(deck['order']):
        p = os.path.join(root, 'project', 'slides', sid + '.html')
        if not strict and not os.path.exists(p):
            print('not written yet:', sid)
            deck['order'].remove(sid)
            continue
        s = open(p, encoding='utf-8').read()
        s = s.replace('src="img/', 'src="' + url)
        m = re.search(r'<aside>(.*?)</aside>', s, re.S)
        notes.append(html.unescape(m.group(1)).strip() if m else '')
        secs.append(s)
    return deck, css, links, secs, notes


def clean_note(n):
    """The speaker note as it should read in PowerPoint: one paragraph, click marks kept."""
    return re.sub(r'\s+', ' ', n).strip()
