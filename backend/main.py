import os, secrets, hashlib, hmac, random, json, io, smtplib, time
from email.message import EmailMessage
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, MetaData, Table, Column, Integer, String, Float, Text, select, insert, update
from machine_learning.model import score, metrics, source
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table as PDFTable, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from xml.sax.saxutils import escape
app=FastAPI(title='FraudShield AI X'); root=Path(__file__).resolve().parents[1]
engine=create_engine(os.getenv('DATABASE_URL','sqlite:///shieldnexus.db'),pool_pre_ping=True); meta=MetaData()
users=Table('users',meta,Column('name',String(40),primary_key=True),Column('salt',String(32)),Column('digest',String(64)),Column('role',String(20)))
tx=Table('transactions',meta,Column('id',Integer,primary_key=True,autoincrement=True),Column('sender',String(40)),Column('receiver',String(40)),Column('channel',String(20)),Column('amount',Float),Column('risk',Float),Column('shap',Text),Column('decision',String(20)))
audit=Table('audit',meta,Column('id',Integer,primary_key=True,autoincrement=True),Column('actor',String(40)),Column('action',String(250)),Column('created',String(40)))
meta.create_all(engine); sessions={}
def log(c,n,a): c.execute(insert(audit).values(actor=n,action=a,created=time.strftime('%Y-%m-%d %H:%M:%S',time.gmtime())))
def who(r,admin=False):
 s=sessions.get(r.cookies.get('shield')); 
 if not s or s[1]<time.time(): raise HTTPException(401,'Sign in required')
 with engine.connect() as c: u=c.execute(select(users).where(users.c.name==s[0])).mappings().first()
 if not u or (admin and u['role']!='admin'): raise HTTPException(403,'Admin required')
 return dict(u)
def digest(p,s): return hashlib.pbkdf2_hmac('sha256',p.encode(),bytes.fromhex(s),310000).hex()
class Login(BaseModel):
 name:str=Field(min_length=3,max_length=40); password:str=Field(min_length=10,max_length=128)
@app.post('/api/register')
def register(t:Login):
 with engine.begin() as c:
  if c.execute(select(users).where(users.c.name==t.name)).first(): raise HTTPException(409,'Account exists')
  role='admin' if not c.execute(select(users).limit(1)).first() else 'customer'; s=secrets.token_hex(16); c.execute(insert(users).values(name=t.name,salt=s,digest=digest(t.password,s),role=role)); log(c,t.name,'Registered')
 return {'ok':True}
@app.post('/api/login')
def login(t:Login,response:Response):
 with engine.begin() as c:
  u=c.execute(select(users).where(users.c.name==t.name)).mappings().first()
  if not u or not hmac.compare_digest(u['digest'],digest(t.password,u['salt'])): raise HTTPException(401,'Invalid credentials')
  log(c,t.name,'Login')
 token=secrets.token_urlsafe(32); sessions[token]=(t.name,time.time()+28800); response.set_cookie('shield',token,httponly=True,samesite='strict',max_age=28800); return {'name':t.name,'role':u['role']}
@app.post('/api/logout')
def logout(r:Request,response:Response):
 sessions.pop(r.cookies.get('shield'),None); response.delete_cookie('shield'); return {'ok':True}
@app.get('/api/me')
def me(r:Request):
 u=who(r); return {k:u[k] for k in ['name','role']}
class Payment(BaseModel):
 sender:str=Field(min_length=1,max_length=40); receiver:str=Field(min_length=1,max_length=40); amount:float=Field(gt=0,le=10000000); balance:float=Field(ge=0,le=100000000); channel:str='UPI'
def alert(i,risk):
 if not os.getenv('SMTP_HOST') or not os.getenv('ALERT_TO'): return 'Not configured'
 try:
  m=EmailMessage(); m['Subject']='FraudShield simulated risk alert'; m['From']=os.environ['SMTP_FROM']; m['To']=os.environ['ALERT_TO']; m.set_content(f'Simulated transaction {i}: risk {risk}%')
  with smtplib.SMTP(os.environ['SMTP_HOST'],int(os.getenv('SMTP_PORT','587')),timeout=5) as s:
   s.starttls(); s.login(os.environ['SMTP_USER'],os.environ['SMTP_PASSWORD']); s.send_message(m)
  return 'Sent'
 except Exception: return 'Delivery failed'
def add(c,t):
 if t.channel not in ['UPI','NEFT','IMPS','Card','RTGS']: raise HTTPException(400,'Invalid channel')
 risk,ex=score([t.amount,t.balance,max(0,t.balance-t.amount),0,t.amount,0 if t.channel=='Card' else 1]); return c.execute(insert(tx).values(sender=t.sender,receiver=t.receiver,channel=t.channel,amount=t.amount,risk=risk,shap=json.dumps(ex),decision='held' if risk>=70 else 'approved')).inserted_primary_key[0],risk
@app.post('/api/payment')
def payment(t:Payment,r:Request):
 u=who(r)
 if u['role']=='customer': t.sender=u['name']
 with engine.begin() as c: i,risk=add(c,t); log(c,u['name'],f'Simulated payment {i}')
 status=alert(i,risk) if risk>=70 else 'Not triggered'
 with engine.begin() as c: log(c,u['name'],f'Alert {i}: {status}')
 return {'id':i,'risk':risk,'email':status}
@app.post('/api/simulate')
def simulate(r:Request):
 u=who(r,True)
 with engine.begin() as c:
  for _ in range(30): add(c,Payment(sender=f'C{random.randint(1,12)}',receiver=f'C{random.randint(13,20)}',amount=random.randint(100,150000),balance=random.randint(1000,200000),channel=random.choice(['UPI','NEFT','IMPS','Card','RTGS'])))
  log(c,u['name'],'Generated 30 demo payments')
 return {'ok':True}
@app.get('/api/data')
def data(r:Request):
 u=who(r)
 q=select(tx)
 if u['role']=='customer': q=q.where(tx.c.sender==u['name'])
 with engine.connect() as c: rows=[dict(x) for x in c.execute(q.order_by(tx.c.id.desc()).limit(500)).mappings()]
 profiles={}
 for x in rows:
  p=profiles.setdefault(x['sender'],{'customer':x['sender'],'count':0,'total':0,'high':0}); p['count']+=1;p['total']+=x['amount'];p['high']+=int(x['risk']>=70)
 return {'rows':rows,'profiles':list(profiles.values()),'metrics':metrics,'source':source}
@app.get('/api/admin')
def admin(r:Request):
 who(r,True)
 with engine.connect() as c: return {'users':[dict(x) for x in c.execute(select(users.c.name,users.c.role)).mappings()],'audit':[dict(x) for x in c.execute(select(audit).order_by(audit.c.id.desc()).limit(200)).mappings()]}
class Change(BaseModel):
 name:str; role:str
@app.post('/api/admin')
def change(t:Change,r:Request):
 u=who(r,True)
 if t.name==u['name'] or t.role not in ['admin','analyst','customer']: raise HTTPException(400,'Invalid role change')
 with engine.begin() as c:
  if not c.execute(update(users).where(users.c.name==t.name).values(role=t.role)).rowcount: raise HTTPException(404,'User not found')
  log(c,u['name'],f'Role changed for {t.name}: {t.role}')
 return {'ok':True}
class Chat(BaseModel):
 question:str=Field(max_length=500); id:int
@app.post('/api/chat')
def chat(t:Chat,r:Request):
 u=who(r)
 with engine.connect() as c: e=c.execute(select(tx).where(tx.c.id==t.id)).mappings().first()
 if not e or (u['role']=='customer' and e['sender']!=u['name']): raise HTTPException(404,'Transaction not found')
 factors=sorted(json.loads(e['shap']).items(),key=lambda x:abs(x[1]),reverse=True)[:3]
 return {'answer':f"Transaction {t.id}: model score {e['risk']}%. Main SHAP factors (log-odds): {factors}. Review account history and confirm with customer. This is a rule-based assistant, not proof of fraud."}
@app.get('/api/report')
def report(r:Request):
 d=data(r); b=io.BytesIO(); styles=getSampleStyleSheet(); rows=d['rows']; story=[Paragraph('FraudShield AI X | Investigation report',styles['Title']),Paragraph(escape(d['source']),styles['Normal']),Paragraph(f'{len(rows)} recent simulated transactions; {sum(x["risk"]>=70 for x in rows)} high risk.',styles['Normal']),Spacer(1,12),PDFTable([['ID','Sender','Channel','INR','Risk %']]+[[x['id'],x['sender'],x['channel'],round(x['amount'],2),x['risk']] for x in rows],repeatRows=1)]; SimpleDocTemplate(b).build(story); b.seek(0); return StreamingResponse(b,media_type='application/pdf',headers={'Content-Disposition':'attachment; filename=fraud-report.pdf'})
from backend.advanced import install
install(app,engine,meta,users,tx,who,log)
from backend.nexus import install as install_nexus
install_nexus(app,engine,tx,who)
@app.get('/')
def home():
 p=root/'frontend'/'dist'/'index.html'
 if not p.exists(): raise HTTPException(503,'Build frontend: npm install and npm run build in frontend')
 return FileResponse(p)
app.mount('/assets',StaticFiles(directory=root/'frontend'/'dist'/'assets',check_dir=False),name='assets')
