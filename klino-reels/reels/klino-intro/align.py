import numpy as np, re, json, os, subprocess
HERE=os.path.dirname(os.path.abspath(__file__))
SENT=["कॅफे चालवताय?",
"मग रोजच्या फक्त ५ रुपयांत, हा एक टूल तुम्हाला महिन्याला १५ ते २० हजारांचा एक्स्ट्रा फायदा करून देऊ शकतो.",
"तुमच्या कॅफेत रोज नवीन कस्टमर्स येतात, कॉफी पितात, बिल देतात आणि निघून जातात.",
"त्यातले किती लोक पुन्हा येतात?","खूप कमी.",
"आणि Google Review मागितला, तर ‘हो देतो’ म्हणतात आणि बाहेर पडताच विसरतात.",
"इथेच कामाला येतो Klino.","काऊंटरवर फक्त एक QR ठेवा.",
"कस्टमरने स्कॅन केलं की, कोणतंही App न घेता त्याच्या फोनवर Digital Stamp Card सुरू होतं.",
"प्रत्येक व्हिजिटला स्टॅम्प आणि नंतर ऑफर,","म्हणजे वन-टाईम कस्टमर तुमचा Regular बनतो.",
"महिन्याला काही कस्टमर्स जरी रिपीट झाले, तरी १५ ते २० हजारांचा बिझनेस आरामात वाढतो.",
"आणि सोबतच मिळतात 5-Star Google Reviews.",
"आवडलेल्या गोष्टींवर टॅप केलं की Klino चं AI सेकंदांत रिव्ह्यू तयार करतं, आणि कस्टमर स्वतः तो पोस्ट करतो.",
"ना फेक रिव्ह्यूज, ना स्पॅम,","त्यामुळे तुमचं Google प्रोफाइल बॅन होण्याची रिस्कच नाही.",
"वर्षाला फक्त १५०० रुपये म्हणजेच दिवसाचे ५ रुपये.",
"तुमच्या कॅफेसाठी हे सुरू करायचंय?","आत्ताच “Klino” कमेंट करा,","आम्ही सगळी माहिती DM करतो."]
SP={'५':2,'१५':3,'२०':2,'१५००':4,'5-Star':3,'AI':2,'QR':2,'DM':2,'App':1}
def syl(w):
    core=re.sub(r'[^\w\-]','',w)
    if core in SP: return SP[core]
    if re.search('[a-zA-Z]',core): return max(1,len(re.findall(r'[aeiouy]+',core.lower())))
    n=0
    for i,c in enumerate(core):
        o=ord(c)
        if (0x915<=o<=0x939 or 0x958<=o<=0x95F):
            if not (i+1<len(core) and ord(core[i+1])==0x94D): n+=1
        elif 0x904<=o<=0x914: n+=1
    return max(1,n)
raw=subprocess.run(['ffmpeg','-v','error','-i',os.path.join(HERE,'public','vo.mp3'),'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True,check=True).stdout
a=np.frombuffer(raw,dtype=np.int16).astype(float)/32768
hop=160;n=len(a)//hop;e=np.sqrt((a[:n*hop].reshape(n,hop)**2).mean(1));db=20*np.log10(e+1e-9)
sm=np.convolve(db,np.ones(5)/5,'same');thr=np.percentile(sm,50)-18;low=sm<thr
P=[];i=0
while i<n:
    if low[i]:
        j=i
        while j<n and low[j]: j+=1
        if j-i>=10: P.append((i/100,j/100))
        i=j
    else:i+=1
t0=np.argmax(~low)/100; t1=(n-np.argmax(~low[::-1]))/100
cand=[p for p in P if p[0]>t0+0.2 and p[1]<t1-0.1]
W=[sum(syl(w)+0 for w in s.split()) for s in SENT]
T=sum(W); rate=None
# DP: boundaries k=1..S-1 mapped to increasing candidate indices
S=len(SENT); C=len(cand); INF=1e18
def seg_cost(ts,te,w,r):
    exp=w*r; d=(te-ts)-exp; return d*d/exp
best=None
for r in np.linspace(0.12,0.30,73):
    dp=np.full((S,C+1),INF); bk=np.zeros((S,C+1),int)
    # dp[k][j]: first k+1 sentences done, boundary after sentence k at cand j (end of pause j used as start of next)
    for j in range(C): dp[0][j]=seg_cost(t0,cand[j][0],W[0],r)
    for k in range(1,S-1):
        for j in range(C):
            for i2 in range(j):
                v=dp[k-1][i2]
                if v>=INF: continue
                c=v+seg_cost(cand[i2][1],cand[j][0],W[k],r)
                # penalty for long pauses skipped inside sentence
                c+=sum(max(0,(cand[m][1]-cand[m][0])-0.22)*6 for m in range(i2+1,j))
                if c<dp[k][j]: dp[k][j]=c; bk[k][j]=i2
    tot=INF;jb=-1
    for j in range(C):
        if dp[S-2][j]<INF:
            c=dp[S-2][j]+seg_cost(cand[j][1],t1,W[S-1],r)
            if c<tot: tot,jb=c,j
    if best is None or tot<best[0]:
        js=[jb]
        for k in range(S-2,0,-1): js.append(bk[k][js[-1]])
        best=(tot,r,js[::-1])
tot,r,js=best
bounds=[t0]+[x for j in js for x in (cand[j][0],cand[j][1])]+[t1]
sents=[(bounds[2*k],bounds[2*k+1]) for k in range(S)]
print('rate',r,'cost',tot)
words=[]
for k,(s,(a0,a1)) in enumerate(zip(SENT,sents)):
    ws=s.split(); sy=[syl(w) for w in ws]
    # comma sub-phrases snap
    cum=np.cumsum([0]+sy); tot_=cum[-1]
    times=[a0+(a1-a0)*c/tot_ for c in cum]
    inside=[p for p in P if p[0]>a0+0.1 and p[1]<a1-0.1]
    for wi,w in enumerate(ws[:-1]):
        if re.search(r'[,?’”]$',w):
            est=times[wi+1]
            near=[p for p in inside if abs((p[0]+p[1])/2-est)<0.6]
            if near:
                p=min(near,key=lambda p:abs((p[0]+p[1])/2-est))
                # re-interpolate both sides
                L=wi+1
                for q in range(1,L): times[q]=a0+(p[0]-a0)*cum[q]/cum[L]
                times[L]=p[1]
                for q in range(L+1,len(times)-1): times[q]=p[1]+(a1-p[1])*(cum[q]-cum[L])/(tot_-cum[L])
                inside=[x for x in inside if x[0]>p[1]]
    # word ends: next start, but if pause before next, end at pause start
    for wi,w in enumerate(ws):
        words.append(dict(w=w,s=round(float(times[wi]),3),e=round(float(times[wi+1]),3),sent=k))
    print(k,f"{a0:.2f}-{a1:.2f}",SENT[k][:30])
json.dump(dict(words=words,sents=sents,t0=t0,t1=t1),open(os.path.join(HERE,'timing.json'),'w'),ensure_ascii=False,indent=0)
