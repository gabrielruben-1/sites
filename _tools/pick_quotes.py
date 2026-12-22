"""Pick 5 verbatim review sentences from 5 different real-named 5-star reviewers.
Usage: python3 pick_quotes.py reviews.json [exclude_name]  (reviews.json = list of firecrawl-maps review records)
Prints JSON [[sentence, name, "Google review · <age>"], ...] (empty list if fewer than 4 good reviewers)."""
import json, re, sys

GOOD = re.compile(r'professional|clean|on time|honest|quality|price|fair|crew|beautiful|amazing|excellent|explain|quick|fast|thorough|friendly|respons|communicat|detail|trust|reliable|insurance|warranty|recommend|years|best|great job|look(s|ed)? (great|amazing|beautiful|new)|happy|transformed|incredible', re.I)
BAD = re.compile(r"^(and|but|so|also|then|which|that|plus|he then|she then|they then)\b|, Also|\?|!!|http|\$\d|unfortunately|disappoint|\bwish\b|however|can'?t remember|higher than|expensive|pricier|not cheap", re.I)
BIZ = re.compile(r'\b(TM|LLC|Inc|Painting|Remodeling|Security|Realtor|Roofing|Mortgage|Friends|Darkness)\b', re.I)


def realname(n):
    n = re.sub(r'[“"].*?[”"]', '', n).strip(); w = n.split()
    return len(w) >= 2 and all(re.fullmatch(r"[A-Za-z][A-Za-z'\.-]+", x) for x in w[:2]) and not BIZ.search(n) and w[0].lower() != w[1].lower()


def sents(t):
    t = re.sub(r'<br\s*/?>', ' \n', t); out = []
    for part in t.split('\n'):
        part = re.sub(r'\s+', ' ', part).strip()
        out += [x.strip() for x in re.split(r'(?<=[.!])\s+', part) if x.strip()]
    return out


def nm(n):
    n = re.sub(r'\s*[“"].*?[”"]\s*', ' ', n).strip()
    return ' '.join(x[:1].upper() + x[1:] for x in n.split())


def age(t):
    m = re.search(r'(\d+|a) (year|month|week|day)', t or '')
    if not m or (m.group(2) == 'year' and m.group(1) != 'a' and int(m.group(1)) > 2):
        return 'Google review'
    return 'Google review · ' + re.sub(r'^Edited ', '', t)


def pick(reviews, exclude=None):
    best = {}
    for r in reviews:
        n = r.get('author_name') or ''
        if r.get('rating') != 5 or not r.get('text') or not realname(n) or n == exclude:
            continue
        for x in sents(r['text']):
            w = len(x.split())
            if not 8 <= w <= 24 or BAD.search(x) or not x[0].isupper() or not x.endswith(('.', '!')) or re.search(r'[\U0001F300-\U0001FAFF]', x):
                continue
            sc = len(GOOD.findall(x)) * 3 - abs(w - 14) * 0.2 + (1 if re.search(r'\b(we|our|my|us)\b', x, re.I) else 0)
            if sc > 1 and (n not in best or sc > best[n][0]):
                best[n] = (sc, x, r.get('relative_time'))
    top = sorted(best.items(), key=lambda kv: -kv[1][0])[:5]
    top.sort(key=lambda kv: (bool(re.match(r'(He|She|They)\b', kv[1][1])), -(kv[1][0] * 2 - len(kv[1][1].split()) * 0.3)))
    return [[x, nm(n), age(t)] for n, (sc, x, t) in top] if len(top) >= 4 else []


if __name__ == '__main__':
    print(json.dumps(pick(json.load(open(sys.argv[1])), sys.argv[2] if len(sys.argv) > 2 else None), indent=1))
