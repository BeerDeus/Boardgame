import json
from gen_map import MAP, FLOOD0, FLOODS
cells={f"{c},{r}" for r,row in enumerate(MAP['hexMap']) for c,ch in enumerate(row) if ch=='o'}
def nb(k):
    c,r=map(int,k.split(','))
    d=[[1,0],[-1,0],[0,-1],[1,-1],[0,1],[1,1]] if r&1 else [[1,0],[-1,0],[-1,-1],[0,-1],[-1,1],[0,1]]
    return [f"{c+a},{r+b}" for a,b in d if f"{c+a},{r+b}" in cells]
blk={k for k,t in MAP['tiles'].items() if t['terrain']=='water'}|set(FLOOD0)
places={p:f"{v['cell'][0]},{v['cell'][1]}" for p,v in MAP['places'].items()}
for g in [0]+sorted(FLOODS):
    if g: blk|=set(FLOODS[g])
    seen={'3,0'};q=['3,0']
    while q:
        k=q.pop()
        for n in nb(k):
            if n not in seen and n not in blk: seen.add(n);q.append(n)
    print(g, 'injoignables:', [p for p,k in places.items() if k not in seen])
