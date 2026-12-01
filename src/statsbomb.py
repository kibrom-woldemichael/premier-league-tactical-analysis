"""Download pinned StatsBomb events; build two reproducible portfolio projects.
Run from repository root: python src/build.py
"""
from pathlib import Path
import csv, hashlib, json, sqlite3, sys, time, urllib.request, urllib.parse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Arc

ROOT = Path(__file__).resolve().parents[1]
COMMIT = (ROOT/'source_commit.txt').read_text().strip()
BASE = f'https://raw.githubusercontent.com/statsbomb/open-data/{COMMIT}/'
RAW=ROOT/'data/raw'; OUT=ROOT/'data/processed'; REPORT=ROOT/'reports'
for p in [RAW,OUT,REPORT]:p.mkdir(parents=True,exist_ok=True)
MANIFEST={}
def fetch(path):
    dest=RAW/path
    if not dest.exists():
        dest.parent.mkdir(parents=True,exist_ok=True)
        for attempt in range(4):
            try:
                req=urllib.request.Request(BASE+urllib.parse.quote(path),headers={'User-Agent':'football-analytics-portfolio'})
                b=urllib.request.urlopen(req,timeout=60).read();json.loads(b) if path.endswith('.json') else None
                dest.write_bytes(b);break
            except Exception:
                if attempt==3:raise
                time.sleep(2**attempt)
    b=dest.read_bytes();MANIFEST[path]=hashlib.sha256(b).hexdigest()
    return json.loads(b) if path.endswith('.json') else b

def nominal(e):
    """Regulation exposure: clamp each half to 45, excluding stoppage time."""
    if e['period'] not in (1,2):return 90.
    return (e['period']-1)*45+min(45,max(0,e['minute']-(e['period']-1)*45+e['second']/60))

def name(e,key):return e.get(key,{}).get('name')
def normalize(events,match):
    """One row per event for the tactical match. Coordinates in provider units."""
    half_seconds={}
    for e in events:
        h,m,s=map(float,e['timestamp'].split(':'))
        half_seconds[e['period']]=max(half_seconds.get(e['period'],0),h*3600+m*60+s)
    rows=[]
    for e in events:
        if e['period']>2:continue
        p=e.get('pass',{});s=e.get('shot',{});l=e.get('location',[None,None]);end=p.get('end_location',[None,None])
        h,mi,se=map(float,e['timestamp'].split(':'))
        elapsed=(sum(half_seconds.get(i,0) for i in range(1,e['period']))+h*3600+mi*60+se)/60
        rows.append(dict(event_id=e['id'],event_index=e['index'],match_id=match['match_id'],period=e['period'],minute=e['minute'],second=e['second'],elapsed_minute=elapsed,team_id=e['team']['id'],team=name(e,'team'),player_id=e.get('player',{}).get('id'),player=name(e,'player'),position=name(e,'position'),type=name(e,'type'),x=l[0],y=l[1],end_x=end[0],end_y=end[1],recipient_id=p.get('recipient',{}).get('id'),recipient=p.get('recipient',{}).get('name'),pass_complete=int('outcome' not in p) if name(e,'type')=='Pass' else 0,pass_type=p.get('type',{}).get('name'),xg=s.get('statsbomb_xg',0),shot_outcome=s.get('outcome',{}).get('name'),under_pressure=int(e.get('under_pressure',False))))
    return pd.DataFrame(rows)

def player_rows(events,match):
    """Build exposure from starters, substitutions and dismissals; exclude stoppage."""
    active={};totals=defaultdict(lambda:defaultdict(float));players={};positions=defaultdict(Counter)
    for e in events:
        if e['period']>2:continue
        tid=e['team']['id'];pid=e.get('player',{}).get('id');typ=name(e,'type');t=nominal(e)
        if pid:
            players[pid]=(name(e,'player'),tid)
            if name(e,'position'):positions[pid][name(e,'position')]+=1
        if typ=='Starting XI':
            for l in e['tactics']['lineup']:
                pl=l['player'];players[pl['id']]=(pl['name'],tid);active[pl['id']]=0.
        if typ=='Substitution':
            if pid not in active:raise ValueError(f'Unknown outgoing player {pid}')
            totals[pid]['minutes']+=t-active.pop(pid)
            r=e['substitution']['replacement'];players[r['id']]=(r['name'],tid);active[r['id']]=t
        card=e.get('bad_behaviour',e.get('foul_committed',{})).get('card',{}).get('name')
        if card in ('Red Card','Second Yellow') and pid in active:
            totals[pid]['minutes']+=t-active.pop(pid)
        if not pid:continue
        z=totals[pid]
        if typ=='Pass':
            p=e['pass'];z['passes']+=1;ok='outcome' not in p;z['completed_passes']+=ok
            # Operational definition: completed open-play pass ending >=10m nearer goal.
            if ok and p.get('type',{}).get('name') not in ('Corner','Free Kick','Throw-in','Goal Kick','Kick Off') and 'location' in e and 'end_location' in p:
                x,y=e['location'];ex,ey=p['end_location'][:2]
                gain=np.hypot((120-x)*105/120,(40-y)*68/80)-np.hypot((120-ex)*105/120,(40-ey)*68/80)
                z['progressive_passes']+=gain>=10
        elif typ=='Shot':
            z['shots']+=1;z['xg']+=e['shot'].get('statsbomb_xg',0);z['goals']+=e['shot']['outcome']['name']=='Goal'
        elif typ=='Pressure':z['pressures']+=1
        elif typ=='Interception':z['interceptions']+=e['interception']['outcome']['name'] in ('Won','Success','Success In Play','Success Out')
        elif typ=='Duel':z['tackles_won']+=e['duel'].get('type',{}).get('name')=='Tackle' and e['duel'].get('outcome',{}).get('name') in ('Won','Success','Success In Play','Success Out')
    for pid,start in active.items():totals[pid]['minutes']+=90-start
    rows=[]
    keys=['minutes','passes','completed_passes','progressive_passes','shots','xg','goals','pressures','interceptions','tackles_won']
    for pid,z in totals.items():
        if z['minutes']<=0:continue
        n,tid=players[pid]
        rows.append(dict(match_id=match['match_id'],player_id=pid,player=n,team_id=tid,position=positions[pid].most_common(1)[0][0] if positions[pid] else 'Unknown',**{k:z[k] for k in keys}))
    return rows

def pitch(ax):
    ax.set(xlim=(-2,122),ylim=(82,-2),aspect='equal');ax.axis('off')
    for r in [(0,0,120,80),(0,18,18,44),(102,18,18,44),(0,30,6,20),(114,30,6,20)]:ax.add_patch(Rectangle(r[:2],r[2],r[3],fill=False,ec='#91a6b1',lw=1))
    ax.plot([60,60],[0,80],color='#91a6b1');ax.add_patch(Circle((60,40),10,fill=False,ec='#91a6b1'))

