"""Read-only census of task relation links in ~/bob, for closed_after_relation_label.md.

Run: python3 -I link_census.py   (about 2 seconds; writes nothing)
"""
import re,os,sys,collections,datetime as dt,json
root=os.path.expanduser('~/bob')
task=re.compile(r'^(\s*)- \[(.)\] .*#task\b'); bid=re.compile(r'\^([A-Za-z0-9-]+)\s*$')
fld=lambda l,k:(re.search(r'\[%s::\s*([^\]]+?)\s*\]'%k,l) or [None,None])[1]
tasks={};links=[];byid=collections.defaultdict(list)
for d,ds,fs in os.walk(root):
    ds[:]=[x for x in ds if not x.startswith('.') and x not in('_conflicts','node_modules')]
    for f in fs:
        if not f.endswith('.md'):continue
        p=os.path.join(d,f);rel=os.path.relpath(p,root)[:-3]
        try:L=open(p,encoding='utf8').read().split('\n')
        except Exception:continue
        cur=None;ind=0
        for l in L:
            m=task.match(l)
            if m:
                b=bid.search(l);cur=(rel,b[1]) if b else (rel,None);ind=len(m[1])
                t=dict(note=rel,id=b and b[1],st=m[2],closed=fld(l,'closed_at') or fld(l,'completion') or fld(l,'cancelled'),minute=fld(l,'closed_at'),created=fld(l,'created_at') or fld(l,'created'),line=l.strip()[:150])
                if b:tasks[cur]=t;byid[b[1]].append(cur)
                continue
            if cur and cur[1] and '**LINKS:**' in l:
                body=l.split('**LINKS:**',1)[1]
                for e in re.split(r'\s+•\s+',body):
                    w=re.search(r'\[\[([^\]|]*)#\^([A-Za-z0-9-]+)',e)
                    if w:
                        lab=e[:w.start()].strip().rstrip(':').lower()
                        links.append((cur,lab,w[1],w[2]))
def res(src,note,i):
    if not note:return (src[0],i) if (src[0],i) in tasks else None
    if (note,i) in tasks:return (note,i)
    c=[k for k in byid[i] if os.path.basename(k[0])==os.path.basename(note)]
    return c[0] if len(c)==1 else (byid[i][0] if len(byid[i])==1 else None)
def T(s):
    if not s:return None
    try:return dt.datetime.fromisoformat(s) if 'T' in s else None
    except Exception:return None
out=collections.defaultdict(collections.Counter);ex=collections.defaultdict(list)
for s,lab,n,i in links:
    t=res(s,n,i);S=tasks[s]
    if not t:out[lab]['target missing']+=1;continue
    X=tasks[t];a,b=T(S['minute']),T(X['minute'])
    out[lab]['T='+{'x':'done','X':'done','-':'cancelled'}.get(X['st'],'open')]+=1
    out[lab]['S='+{'x':'done','-':'cancelled'}.get(S['st'],'open')]+=1
    if a and b:
        d=(a-b).total_seconds()/60
        k='S closed >60m before T' if d<-60 else 'S closed within 60m of T' if d<=60 else 'S closed >60m after T'
        out[lab][k]+=1
        if -60<=d<=60: ex[lab].append((round(d),s,t))
    elif S['st']=='x' and X['st'] in ' */?': out[lab]['S done, T still open']+=1
    if S['st']=='x' and X['st']=='-': out[lab]['S done, T CANCELLED']+=1;ex['CANCEL '+lab].append((s,t))
for k,v in sorted(out.items(),key=lambda x:-sum(x[1].values()))[:14]:print(repr(k),dict(v))
print();
for k in ex:
    if k.startswith('CANCEL'):print(k,len(ex[k]),ex[k][:6])
print(len(tasks),len(links))
print('=====')
import statistics as st
for lab in ('implemented by','verified by','extended by'):
    g=[];ref=0;n=0;dep=0;early=0;lag=[]
    for s,l,nn,i in links:
        if l!=lab:continue
        t=res(s,nn,i);n+=1;ref+= '#ref' in tasks[s]['line']
        if not t:continue
        a,b=T(tasks[s]['minute']),T(tasks[t]['minute'])
        if a and b:g.append((b-a).total_seconds()/3600)
    g.sort()
    print(lab,'n',n,'#ref sources',ref,'with both minutes',len(g),'median h S before T',round(st.median(g),1) if g else None,'p90',round(g[int(len(g)*.9)],1) if g else None)
# hand follow-up closes: S has ANY block link (line or children) to T, or T to S; S closed 0..15m after T, not embedded
pairs=collections.Counter();samples=[];emb=0;embx=0
wl=re.compile(r'(!?)\[\[([^\]|]*)#\^([A-Za-z0-9-]+)')
for d,ds,fs in os.walk(root):
    ds[:]=[x for x in ds if not x.startswith('.') and x not in('_conflicts','node_modules')]
    for f in fs:
        if not f.endswith('.md') or re.match(r'\d{8}\.md',f):continue
        rel=os.path.relpath(os.path.join(d,f),root)[:-3];cur=None;ind=0
        for l in open(os.path.join(d,f),encoding='utf8',errors='replace').read().split('\n'):
            m=task.match(l)
            if m:
                b=bid.search(l);cur=(rel,b[1]) if b else None;ind=len(m[1])
            elif l and not l[0].isspace():cur=None
            if not cur:continue
            kind='LINKS' if '**LINKS:**' in l else 'DEP' if 'DEPENDS ON' in l else None if re.search(r'\*\*(BLOCKS|LINKED FROM|MOVED|BACKLINKS)',l) else 'text'
            if not kind:continue
            for w in wl.finditer(l):
                t=res(cur,w[2],w[3])
                if not t or t==cur:continue
                if w[1] and kind=='text':
                    emb+=1;embx+=t[0]!=cur[0]
                a,b=T(tasks[cur]['minute']),T(tasks[t]['minute'])
                if a and b:
                    x=(a-b).total_seconds()/60
                    if 0<=x<=15:pairs[kind+(' embed' if w[1] else '')+' S<=15m after T']+=1;samples.append((kind,round(x),cur,t))
                    elif -15<=x<0:pairs[kind+' T<=15m after S']+=1
print('embedded subtask edges',emb,'cross-note',embx);print(pairs)
sts=collections.Counter(t['st'] for t in tasks.values());print(sts)

print('===== replaced targets, closes without a Bob minute, tasks that would wait')
gone=collections.defaultdict(set)
for s,l,n,i in links:
    if l in('superseded by','duplicate of','merged into','obsoleted by'):gone[s].add(l)
c=collections.Counter()
for s,l,n,i in links:
    if l in('implemented by','verified by'):
        t=res(s,n,i)
        if t and tasks[t]['st']=='-':c['replaced' if gone.get(t) else 'plain cancel']+=1
print('Done sources whose target was cancelled:',dict(c))
done=nomin=0
for d,ds,fs in os.walk(root):
    ds[:]=[x for x in ds if not x.startswith('.') and x not in('_conflicts','node_modules')]
    for f in fs:
        if not f.endswith('.md'):continue
        for l in open(os.path.join(d,f),encoding='utf8',errors='replace'):
            m=task.match(l)
            if m and m[2]=='x' and '2026-12-23'<=(fld(l,'completion') or '')<='2026-12-27':
                done+=1;nomin+=not fld(l,'closed_at')
print('closed 12-23..12-27:',done,'without closed_at:',nomin)
iv=[]
for s,l,n,i in links:
    if l=='implemented by' and res(s,n,i):
        t=tasks[res(s,n,i)];a=T(tasks[s]['minute']);b=T(t['minute']) or (dt.datetime(2026,12,28) if t['st'] in ' */?' else None)
        if a and b and b>a:iv.append((a,b))
k=[sum(a<=dt.datetime(2026,12,17)+dt.timedelta(hours=6*h)<b for a,b in iv) for h in range(44)]
print('waiting at once since 12-17: median',st.median(k),'max',max(k))
