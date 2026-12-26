"""Everything in the table is in each of the three orders, once and sorted, and nothing else is.   check.py TABLE.tsv.zst OUTDIR"""
import gzip,json,sys,subprocess,collections,hashlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); import build
out=Path(sys.argv[2]); d=next((out/'d').iterdir())
def h(lines):
    n=t=0
    for x in lines: n+=1; t=(t+int.from_bytes(hashlib.blake2b(x.encode(),digest_size=8).digest(),'big'))%2**64
    return n,t
print('table',want:=h(f'{s}\t{y}\t{t}\t{n}' for s,y,t,n in build.rows(sys.argv[1])))
for k in 'yat':
    n=len(json.loads((d/f'{k}.json').read_bytes())); prev=None; bad=0; out_=[]
    def lines():
        global prev,bad
        for i in range(n):
            for x in gzip.decompress((d/k/f'{i}.gz').read_bytes()).decode().split('\n'):
                v=x.split('\t'); assert len(v)==4,x
                q=int(v[1]) if k=='y' else (build.fold(v[0]) or '~').encode() if k=='a' else (build.ARTICLE.sub('',build.fold(build.TAG.sub('',v[2]))) or '~').encode()
                if prev is not None and q<prev: bad+=1
                prev=q; yield x
    got=h(lines()); print(k,got,'same' if got==want else 'DIFFERENT','out of order',bad)
