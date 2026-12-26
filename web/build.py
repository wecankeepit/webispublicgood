"""Files for the site, from the finished table.   build.py TABLE.tsv.zst OUTDIR [PROCESSES]

The table's first four columns are read, nothing else: last name, year, title, number. The number becomes a score from 1 to 100.
Writes OUTDIR/index.html and OUTDIR/d/<version>/{y,a,t}/<n>.gz (by year, author, title; PER lines each) with y.json, a.json, t.json (what each file starts with).
"""
import gzip
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import time
import unicodedata
from collections import deque
from itertools import islice
from multiprocessing import get_context
from pathlib import Path

Pool = get_context('spawn').Pool   # a forked worker would hold the sorts' pipes open, and they would wait forever

PER, HERE = 5000, Path(__file__).parent
MEMORY, TEMP = os.environ.get('SITE_SORT', '1G'), os.environ.get('TMPDIR', '/tmp')
SPECIAL = str.maketrans({'ß': 'ss', 'ø': 'o', 'æ': 'ae', 'œ': 'oe', 'ł': 'l', 'đ': 'd', 'ð': 'd', 'þ': 'th', 'ı': 'i'})
ARTICLE, TAG = re.compile(r'^(?:the|a|an) (?=\S)'), re.compile(r' \([A-Z][^()]*\)$')


def fold(s):
    s = unicodedata.normalize('NFD', s.lower().translate(SPECIAL))
    return ' '.join(re.findall(r'[^\W_]+', ''.join(c for c in s if not unicodedata.combining(c))))


def score(n):
    return min(100, 1+round(10*math.log2(max(1, n))))


def rows(table):
    src = subprocess.Popen(['zstd', '-dcq', table], stdout=subprocess.PIPE)
    next(src.stdout)
    for line in src.stdout:
        s, y, t, n = line.decode().rstrip('\n').split('\t')[:4]
        yield s, int(y), t, score(int(n))
    if src.wait():
        raise SystemExit('reading the table failed')


def keyed(lines):
    """Rows of the table -> lines with the two sort keys in front: author, title."""
    out = []
    for s, y, t, n in lines:
        when, body = f'{y+5000:05d}', f'{s}\t{y}\t{t}\t{n}'
        name = fold(s) or '~'
        title = ARTICLE.sub('', fold(TAG.sub('', t))) or '~'
        out.append((f'{name}\t{when}\t{title[:60]}\t{body}\n', f'{title}\t{name}\t{when}\t{body}\n', body))
    return out


def pack(job):
    path, lines, kind = job
    first = lines[0].split('\t')[0 if kind != 'y' else 1]
    body = '\n'.join(x.rstrip('\n') if kind == 'y' else x.rstrip('\n').split('\t', 3)[3] for x in lines)
    Path(path).write_bytes(gzip.compress(body.encode(), 9, mtime=0))
    return int(first) if kind == 'y' else first[:40]


def batches(it, n):
    it = iter(it)
    while x := list(islice(it, n)):
        yield x


def main(table, out, procs):
    start, out = time.time(), Path(out)
    work = out/'d'/'new'
    for k in 'yat':
        (work/k).mkdir(parents=True)
    env = dict(os.environ, LC_ALL='C')
    sorts = {k: subprocess.Popen(['sort', '-S', MEMORY, '-T', TEMP, '-o', out/f'{k}.sorted'], stdin=subprocess.PIPE, env=env) for k in 'at'}
    count, sha = 0, hashlib.sha256()

    def write(pool, kind, lines):
        return pool.imap(pack, ((str(work/kind/f'{i}.gz'), x, kind) for i, x in enumerate(batches(lines, PER))))
    with Pool(procs) as pool, Pool(procs) as packers:
        def by_year():
            nonlocal count
            lots = batches(rows(table), 20000)
            while some := list(islice(lots, 4*procs)):   # a few at a time: finished lots would pile up in memory
                for part in pool.imap(keyed, some):
                    sorts['a'].stdin.writelines(x[0].encode() for x in part)
                    sorts['t'].stdin.writelines(x[1].encode() for x in part)
                    count += len(part)
                    yield from (x[2] for x in part)
        first = {'y': list(write_year(packers, 2*procs, work, by_year()))}
        for k, p in sorts.items():
            p.stdin.close()
            if p.wait():
                raise SystemExit('sorting failed')
            with (out/f'{k}.sorted').open(encoding='utf-8', newline='\n') as f:
                first[k] = list(write(pool, k, f))
            (out/f'{k}.sorted').unlink()
    ends = [None, None]
    y0 = gzip.decompress((work/'y/0.gz').read_bytes()).decode().split('\n')[0].split('\t')[1]
    y1 = gzip.decompress((work/f"y/{len(first['y'])-1}.gz").read_bytes()).decode().split('\n')[-1].split('\t')[1]
    ends = [int(y0), int(y1)]
    for k, v in first.items():
        assert len(v) == math.ceil(count/PER), (k, len(v), count)
        text = json.dumps(v, ensure_ascii=False, separators=(',', ':')).encode()
        sha.update(text)
        (work/f'{k}.json').write_bytes(text)
    version = sha.hexdigest()[:10]
    work.rename(out/'d'/version)
    page = (HERE/'index.html').read_text(encoding='utf-8').replace('@META@', json.dumps(dict(v=version, n=count, per=PER, ends=ends)))
    (out/'index.html').write_text(page, encoding='utf-8')
    print(json.dumps(dict(books=count, files=3*len(first['y']), version=version, ends=ends, seconds=round(time.time()-start))))


def write_year(packers, most, work, lines):
    room = deque()   # at most this many files in the making
    for i, x in enumerate(batches(lines, PER)):
        room.append(packers.apply_async(pack, ((str(work/'y'/f'{i}.gz'), x, 'y'),)))
        if len(room) >= most:
            yield room.popleft().get()
    while room:
        yield room.popleft().get()


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 4)
