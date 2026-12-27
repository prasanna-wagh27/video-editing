import shapefile,heapq,json,math,collections
from geo import hv
G=collections.defaultdict(dict);k=lambda p:(round(p[1],3),round(p[0],3))
for s in shapefile.Reader('rail/ne_10m_railroads').iterShapes():
    x0,y0,x1,y1=s.bbox
    if x1<68 or x0>90 or y1<15 or y0>35: continue
    ps=list(s.parts)+[len(s.points)]
    for a,b in zip(ps,ps[1:]):
        q=[k(p) for p in s.points[a:b]]
        for u,v in zip(q,q[1:]):
            if u!=v: G[u][v]=G[v][u]=hv(u,v)
N=list(G)
# stitch tiny gaps
g=collections.defaultdict(list)
for n in N: g[(int(n[0]*20),int(n[1]*20))].append(n)
for n in N:
    if len(G[n])==1:
        a,b=int(n[0]*20),int(n[1]*20)
        for i in(-1,0,1):
            for j in(-1,0,1):
                for m in g[(a+i,b+j)]:
                    if m!=n and m not in G[n] and hv(m,n)<4: G[n][m]=G[m][n]=hv(m,n)*3
def sp(a,b):
    a,b=[min(N,key=lambda n:hv(n,p)) for p in(a,b)]
    D={a:0};P={};Q=[(0,a)]
    while Q:
        d,u=heapq.heappop(Q)
        if u==b:break
        if d>D[u]:continue
        for v,w in G[u].items():
            if d+w<D.get(v,1e9):D[v]=d+w;P[v]=u;heapq.heappush(Q,(d+w,v))
    r=[b]
    while r[-1]!=a:r.append(P[r[-1]])
    return r[::-1]
S=dict(csmt=(18.94,72.836),nashik=(19.947,73.843),bhus=(21.048,75.788),itarsi=(22.608,77.768),bhopal=(23.267,77.413),jhansi=(25.444,78.553),agra=(27.158,78.006),delhi=(28.642,77.22),amb=(30.338,76.827),asr=(31.633,74.867),ldh=(30.912,75.848),kota=(25.223,75.88),ratlam=(23.34,75.053),vad=(22.31,73.181),surat=(21.205,72.841),bct=(18.97,72.819),pune=(18.529,73.874))
def route(*n):
    o=[]
    for a,b in zip(n,n[1:]):
        r=sp(S[a],S[b]); d=sum(hv(x,y) for x,y in zip(r,r[1:])); print(a,b,round(d),'crow',round(hv(S[a],S[b])),'miss',round(hv(r[0],S[a])),round(hv(r[-1],S[b]))); o+=r if not o else r[1:]
    return o
json.dump(dict(up=route('csmt','nashik','bhus','itarsi','bhopal','jhansi','agra','delhi','amb'),down=route('asr','ldh','amb','delhi','kota','ratlam','vad','surat','bct')),open('rt/rail.json','w'))
