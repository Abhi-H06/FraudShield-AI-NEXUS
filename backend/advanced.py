import json, os, time, secrets
from collections import defaultdict
import networkx as nx
from fastapi import HTTPException
from sqlalchemy import Table, Column, Integer, String, Float, Text, select, insert, update

def install(app,engine,meta,users,tx,who,log):
 from fastapi import Request
 from pydantic import BaseModel, Field
 cases=Table('cases',meta,Column('id',Integer,primary_key=True),Column('status',String(20)),Column('note',Text))
 events=Table('security_events',meta,Column('id',Integer,primary_key=True,autoincrement=True),Column('actor',String(40)),Column('device',String(100)),Column('region',String(80)),Column('risk',Float),Column('created',Float))
 meta.create_all(engine)
 def analyst(r):
  u=who(r)
  if u['role'] not in ('admin','analyst'): raise HTTPException(403,'Analyst required')
  return u
 @app.get('/api/intelligence')
 def intelligence(r:Request):
  analyst(r)
  with engine.connect() as c:
   rows=list(c.execute(select(tx).order_by(tx.c.id.desc()).limit(2000)).mappings()); cs=[dict(x) for x in c.execute(select(cases)).mappings()]; ev=[dict(x) for x in c.execute(select(events).order_by(events.c.id.desc()).limit(100)).mappings()]
  g=nx.DiGraph(); incoming=defaultdict(set)
  for x in rows:
   g.add_edge(x['sender'],x['receiver']); incoming[x['receiver']].add(x['sender'])
  rings=[sorted(s) for s in nx.strongly_connected_components(g) if len(s)>1]
  hubs=[{'account':k,'distinct_senders':len(v)} for k,v in incoming.items() if len(v)>=3]
  return {'rings':rings,'hubs':hubs,'cases':cs,'events':ev,'centrality':nx.pagerank(g) if len(g) else {}}
 class Review(BaseModel):
  id:int; status:str; note:str=Field(max_length=1000)
 @app.post('/api/review')
 def review(t:Review,r:Request):
  u=analyst(r)
  if t.status not in ('approved','rejected','escalated'): raise HTTPException(400,'Invalid status')
  with engine.begin() as c:
   if not c.execute(select(tx).where(tx.c.id==t.id)).first(): raise HTTPException(404,'Unknown payment')
   if c.execute(select(cases).where(cases.c.id==t.id)).first(): c.execute(update(cases).where(cases.c.id==t.id).values(status=t.status,note=t.note))
   else: c.execute(insert(cases).values(id=t.id,status=t.status,note=t.note))
   c.execute(update(tx).where(tx.c.id==t.id).values(decision=t.status)); log(c,u['name'],f'Case {t.id}: {t.status}')
  return {'ok':True}
 class Signal(BaseModel):
  device:str=Field(min_length=1,max_length=100); region:str=Field(min_length=1,max_length=80)
 @app.post('/api/signal')
 def signal(t:Signal,r:Request):
  u=who(r)
  with engine.begin() as c:
   prior=list(c.execute(select(events).where(events.c.actor==u['name']).order_by(events.c.id.desc()).limit(30)).mappings()); risk=10+45*bool(prior and t.device not in {x['device'] for x in prior})+35*bool(prior and t.region not in {x['region'] for x in prior}); c.execute(insert(events).values(actor=u['name'],device=t.device,region=t.region,risk=risk,created=time.time())); log(c,u['name'],'Simulated device signal')
  return {'risk':risk,'challenge':risk>=70}
