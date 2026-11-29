import json,sys
m=json.load(open('/home/user/Boardgame/levels/maps/etape2.map.json'))
cells={f"{c},{r}" for r,row in enumerate(m['hexMap']) for c,ch in enumerate(row) if ch=='o'}
def nb(c,r):
    d=[[1,0],[-1,0],[0,-1],[1,-1],[0,1],[1,1]] if r&1 else [[1,0],[-1,0],[-1,-1],[0,-1],[-1,1],[0,1]]
    return [f"{c+a},{r+b}" for a,b in d if f"{c+a},{r+b}" in cells]
water={k for k,t in m['tiles'].items() if t['terrain']=='water'}
for k in sorted(cells,key=lambda s:(int(s.split(',')[1]),int(s.split(',')[0]))):
    print(k, m['tiles'][k]['code'], m['tiles'][k].get('label',''), '->', ' '.join(nb(*map(int,k.split(',')))))
