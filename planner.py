"""A deterministic, synthetic household simulation with process-isolated sessions."""
import json, subprocess, sys, uuid, base64, zlib, time
from pathlib import Path

def budget(state,event):
    return state['income']+event['pay'],state['essentials']+event['cost']
def debt_minimum(state):
    return min(state['minimum'],state['debt'])
def liquidity(state,free):
    return max(-state['reserve'], min(free,max(0,state['target']-state['reserve'])))
def goals(available,debt_left):
    extra=min(debt_left,available//2)
    return extra,available-extra

def plan(before,event):
    income,cost=budget(before,event)
    due=debt_minimum(before)
    free=income-cost-event['once']-due
    reserve=liquidity(before,free)
    gap=max(0,reserve-free)
    extra,study=goals(max(0,free-reserve),before['debt']-due)
    after=dict(before,income=income,essentials=cost,reserve=before['reserve']+reserve,
               debt=before['debt']-due-extra,fund=before['fund']+study)
    assert income+gap==cost+event['once']+due+reserve+extra+study
    assert min(after['reserve'],after['fund'],after['debt'])>=0
    return dict(event=event,before=before,after=after,free=free,due=due,
                reserve=reserve,extra=extra,study=study,gap=gap,
                trace=[f"R1 Budget: {income} income less {cost} living and {event['once']} one-off.",
                       f"R2 Debt: {due} minimum reserved from {before['debt']} outstanding.",
                       f"R3/R4 Reserve: {reserve:+} against a target of {before['target']}. Uncovered gap {gap}.",
                       f"R5 Goals: {extra} extra debt payment and {study} study savings."])

def cli(pack,op,text):
    return subprocess.check_output(['meko-cli',op,text,'--datapack',pack,'--json'],text=True,timeout=100)
def read(pack,key):
    prefix='LedgerIQ '+key+' '
    for _ in range(4):
        response=json.loads(cli(pack,'search',prefix.strip()))
        for rank,m in enumerate(response['results'].get('memory') or [],1):
            if m['memory'].startswith(prefix):
                return json.loads(m['memory'][len(prefix):]),rank
        time.sleep(1)
    raise LookupError(key)
def session(pack,i,event):
    key='month'+str(i)
    record,rank=read(pack,key)
    out=plan(record['state'],event)
    out.update(source=key,rank=rank,previous=record['decision'])
    saved=dict(state=out['after'],decision=out['trace'][-1],event=event['name'])
    cli(pack,'add_memory','LedgerIQ month'+str(i+1)+' '+json.dumps(saved,separators=(',',':')))
    return out
def run(live):
    state=json.loads(Path('household.json').read_text())
    events=state.pop('events')
    rows=[]
    pack='fixture'
    if live:
        pack='ledger-'+uuid.uuid4().hex[:10]
        subprocess.run(['meko-cli','create_datapack',pack],check=True)
        cli(pack,'add_memory','LedgerIQ month0 '+json.dumps(dict(state=state,decision='Initial profile'),separators=(',',':')))
    for i,event in enumerate(events):
        if live:
            output=subprocess.check_output([sys.executable,__file__,'session',pack,str(i),json.dumps(event)],text=True)
            row=json.loads(output)
            assert row['before']==state
            assert row['previous']==(rows[-1]['trace'][-1] if rows else 'Initial profile')
        else:
            row=plan(state,event)
        rows.append(row)
        state=row['after']
    data=dict(pack=pack,rows=rows,mode='Live Meko' if live else 'Offline')
    if live:
        final,rank=read(pack,'month4')
        assert final['state']==state
        data['final_rank']=rank
        print('LEDGER='+base64.b64encode(zlib.compress(json.dumps(data).encode())).decode(),flush=True)
    Path('live.json' if live else 'fixture.json').write_text(json.dumps(data,indent=2))
    if live:
        cli(pack,'upload','rules.md')
        print('Rules indexed',flush=True)
        cli(pack,'upload','live.json')
        print('Plan indexed',flush=True)

if __name__=='__main__':
    if sys.argv[1:2]==['session']:
        print(json.dumps(session(sys.argv[2],int(sys.argv[3]),json.loads(sys.argv[4]))))
    else:
        run('--live' in sys.argv)
