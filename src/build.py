from statsbomb import *

def main():
    (REPORT/'statsbomb-logo.png').write_bytes(fetch('img/SB - Icon Lockup - Colour positive.png'))
    (ROOT/'data/STATS_BOMB_LICENSE.pdf').write_bytes(fetch('LICENSE.pdf'))
    m=next(m for m in fetch('data/matches/2/27.json') if m['match_id']==3754261)
    tactical=normalize(fetch('data/events/3754261.json'),m)
    tactical.to_csv(OUT/'tactical_events.csv',index=False)
    shots=tactical[tactical.type=='Shot'].copy();shots.to_csv(OUT/'shots.csv',index=False)
    summary=[]
    for team,g in tactical.groupby('team'):
        passes=g[g.type=='Pass'];sh=g[g.type=='Shot'];opp=tactical[(tactical.team!=team)&(tactical.type=='Pass')&(tactical.x<72)]
        defensive_pressures=g[(g.type=='Pressure')&(g.x>48)]
        summary.append(dict(team=team,shots=len(sh),xg=sh.xg.sum(),goals=(sh.shot_outcome=='Goal').sum(),passes=len(passes),completed_passes=passes.pass_complete.sum(),pass_completion=passes.pass_complete.mean(),pressures=(g.type=='Pressure').sum(),pressures_attacking_60=len(defensive_pressures),opposition_passes_own_60=len(opp),opposition_passes_per_pressure=len(opp)/len(defensive_pressures) if len(defensive_pressures) else None))
    sm=pd.DataFrame(summary);sm.to_csv(OUT/'tactical_summary.csv',index=False)
    # Only completed pre-first-substitution passes between starters; transparent network.
    first_sub=tactical[tactical.type=='Substitution'].event_index.min()
    starter_ids=set()
    for e in fetch('data/events/3754261.json'):
        if e['type']['name']=='Starting XI':starter_ids.update(z['player']['id'] for z in e['tactics']['lineup'])
    passes=tactical[(tactical.type=='Pass')&(tactical.pass_complete==1)&(tactical.event_index<first_sub)&tactical.player_id.isin(starter_ids)&tactical.recipient_id.isin(starter_ids)]
    edges=passes.groupby(['team','player_id','player','recipient_id','recipient']).size().reset_index(name='passes');edges.to_csv(OUT/'passing_network_edges.csv',index=False)
    plt.rcParams.update({'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'figure.facecolor':'#f6f8fa','axes.facecolor':'#f6f8fa','font.size':10})
    colors={'Arsenal':'#d1495b','Leicester City':'#2463a7'}
    fig,axs=plt.subplots(1,2,figsize=(13,4.8))
    for ax,(team,g) in zip(axs,shots.groupby('team')):
        pitch(ax);ax.scatter(g.x,g.y,s=50+g.xg*900,c=colors[team],alpha=.65,edgecolors='white')
        goals=g[g.shot_outcome=='Goal'];ax.scatter(goals.x,goals.y,s=60+goals.xg*900,facecolors='none',edgecolors='black',linewidths=1.6)
        ax.set_title(f'{team} | {len(g)} shots | {g.xg.sum():.2f} xG',weight='bold')
    fig.suptitle('Arsenal 2–1 Leicester City | 14 February 2016',fontsize=17,weight='bold');fig.text(.5,.03,'Attack left to right for both teams | bubble size = xG | black ring = goal | StatsBomb Open Data',ha='center',fontsize=9)
    fig.savefig(REPORT/'shot_map.png',dpi=160,bbox_inches='tight');plt.close(fig)
    fig,ax=plt.subplots(figsize=(11,4.5))
    for team,g in shots.groupby('team'):
        ax.step([0]+g.elapsed_minute.tolist()+[tactical.elapsed_minute.max()],[0]+g.xg.cumsum().tolist()+[g.xg.sum()],where='post',label=team,color=colors[team],lw=2.5)
    cards=[e for e in fetch('data/events/3754261.json') if e.get('bad_behaviour',e.get('foul_committed',{})).get('card',{}).get('name') in ('Red Card','Second Yellow')]
    for e in cards:
        t=tactical.loc[tactical.event_id==e['id'],'elapsed_minute'].iloc[0];ax.axvline(t,color='#888',ls='--');ax.text(t+1,.08,f'{name(e,"player")}\ndismissed',fontsize=9)
    ax.set(xlabel='Elapsed minutes including stoppage time',ylabel='Cumulative expected goals',title='Chance accumulation and dismissal context');ax.legend();fig.tight_layout();fig.savefig(REPORT/'xg_timeline.png',dpi=160);plt.close(fig)
    fig,axs=plt.subplots(1,2,figsize=(13,5))
    for ax,(team,g) in zip(axs,passes.groupby('team')):
        pitch(ax);loc=g.groupby('player_id')[['x','y']].mean();names=g.drop_duplicates('player_id').set_index('player_id').player.to_dict()
        for r in edges[edges.team==team].itertuples():
            if r.passes>=3 and r.player_id in loc.index and r.recipient_id in loc.index:
                a=loc.loc[r.player_id];b=loc.loc[r.recipient_id];ax.plot([a.x,b.x],[a.y,b.y],color=colors[team],alpha=.35,lw=r.passes/3)
        for pid,r in loc.iterrows():
            ax.scatter(r.x,r.y,s=180,color=colors[team],zorder=3,edgecolors='white');ax.text(r.x,r.y-3,{'Eraso':'Monreal','Moruno':'Bellerín'}.get(names[pid].split()[-1],names[pid].split()[-1]),ha='center',fontsize=8)
        ax.set_title(team,weight='bold')
    fig.suptitle('Completed passing connections before the first substitution',fontsize=15,weight='bold');fig.text(.5,.03,'Mean pass origin positions | links shown at 3+ passes | both teams attack right | StatsBomb Open Data',ha='center',fontsize=9)
    fig.savefig(REPORT/'passing_network.png',dpi=160,bbox_inches='tight');plt.close(fig)

    from PIL import Image
    logo=Image.open(REPORT/'statsbomb-logo.png').convert('RGBA');logo.thumbnail((180,50))
    for chart in ['shot_map.png','xg_timeline.png','passing_network.png']:
        im=Image.open(REPORT/chart).convert('RGB');canvas=Image.new('RGB',(im.width,im.height+70),'white');canvas.paste(im,(0,0));canvas.paste(logo,(im.width-logo.width-20,im.height+10),logo);canvas.save(REPORT/chart)
    red_indices=[e['index'] for e in cards]
    phases=[]
    red=min(red_indices)
    for label,g in [('Before dismissal',tactical[tactical.event_index<red]),('After dismissal',tactical[tactical.event_index>red])]:
        for team in tactical.team.unique():
            s=g[(g.team==team)&(g.type=='Shot')]
            phases.append(dict(phase=label,team=team,shots=len(s),xg=s.xg.sum()))
    pd.DataFrame(phases).to_csv(OUT/'dismissal_phases.csv',index=False)
    results={'summary':sm.to_dict('records'),'dismissal_phases':phases,'match_id':3754261,'first_sub_event_index':int(first_sub),'dismissal_event_index':red,'source_commit':COMMIT}
    (REPORT/'results.json').write_text(json.dumps(results,indent=2,ensure_ascii=False))
    (ROOT/'data/source_manifest.json').write_text(json.dumps({'commit':COMMIT,'files':dict(sorted(MANIFEST.items()))},indent=2))
    print(json.dumps(results,indent=2,ensure_ascii=False))
if __name__=='__main__':main()
