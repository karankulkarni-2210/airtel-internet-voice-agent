"""Offline structural and trace check. Never calls an API. Run python3 check.py."""
import csv, json, statistics, math, sys
from pathlib import Path
root = Path(__file__).resolve().parent
def require(condition, why):
    if not condition:
        raise ValueError(why)

def audit(trace):
    # Reviewer marks recap and approval against the same proposal revision.
    events = trace.split()
    require(events, 'missing trace')
    require(events.count('post') <= 1, 'duplicate POST')
    for i, event in enumerate(events):
        if event == 'post':
            require(i >= 2 and events[i-2:i] == ['recap','yes'], 'missing fresh yes')
            prior = events[:i-2]
            require('verified' in prior, 'not verified')
            prior = prior[::-1]
            require(not any(x in prior[:prior.index('verified')] for x in
                            ['reset','failed','human','transfer']), 'invalid session')
            require(not set(events[:i]) & {'human','transfer'}, 'human override')
        if event in ('id','repeat'):
            require('post' in events[:i] and 'created' in events[events.index('post')+1:i],
                    'no receipt')

def scenario(case, trace):
    events=trace.split()
    required={
        'T01':'verified clear fault tried unresolved recap yes post created id sla',
        'T02':'verified outage eta','T03':'verified exhausted expiry offer',
        'T04':'failed failed offer','T05':'unknown unknown offer',
        'T06':'recap no','T07':'human summary2 transfer',
        'T08':'readback normalized verified','T09':'precall wait result',
        'T10':'error failureline offer','T11':'scope offer',
        'T12':'post created id repeat'
    }
    cursor=iter(events)
    for token in required.get(case,'').split():
        require(token in cursor,case+' missing or out of order: '+token)
    if case in ('T02','T03','T04','T05','T06','T07','T10'):
        require('post' not in events,case+' forbidden ticket')
    if case in ('T02','T03','T04','T05'):
        require(not set(events) & {'line','fault','ok','tried'},case+' forbidden line check')
    if case in ('T03','T04','T05'):
        require(not set(events) & {'area','clear','outage'},case+' forbidden area check')
    if case in ('T04','T05'):
        require(not set(events) & {'verified','disclosed'},case+' account disclosure')
    if case=='T09':
        require(events.count('precall')==1,'repeated pre-call message')

def check():
    contracts = [
        ('verify_account','accounts','GET','mobile account_last4'),
        ('check_outage','outages','GET','pincode'),
        ('run_line_test','line-test','POST','mobile'),
        ('raise_ticket','tickets','POST','mobile issue priority summary')]
    for name, path, method, fields in contracts:
        tool = json.loads((root/'tools'/(name+'.json')).read_text())
        v, p = tool['value'], tool['parameters']
        require(tool['name']==name and tool['key']=='custom_task' and tool['pre_call_message'].strip(), name)
        require(v['url']=='https://api-production-ace1b4c4.up.railway.app/v1/telecom/'+path and v['method']==method, name)
        require(v['api_token']=='Bearer <MESA_CLASS_KEY>' and v['headers']=={'X-Mesa-Soft-Errors':'1'}, name)
        require(v['param']=={k:'%('+k+')s' for k in fields.split()}, name)
        require(set(p['required'])==set(p['properties'])==set(fields.split()), name)
        require(all(x['type']=='string' for x in p['properties'].values()),name)
    require(p['properties']['issue']['enum']=='no_internet slow_speed no_signal billing other'.split(), 'issues')
    require(p['properties']['priority']['enum']==['P1','P2','P3'], 'priorities')
    cases=list(csv.DictReader((root/'eval.csv').open()))
    ids=[f'T{i:02}' for i in range(1,25)]
    require([r['id'] for r in cases]==ids and all(all(r.values()) for r in cases),'eval')
    audit('verified fault recap yes post created id repeat')
    audit('verified recap no')
    for bad in ['verified post','verified recap no post','verified recap yes post post',
                'recap yes post','verified reset recap yes post','verified human recap yes post',
                'verified recap yes edit post','verified recap yes post repeat']:
        try:
            audit(bad)
        except ValueError:
            continue
        raise ValueError('checker accepted unsafe synthetic trace')
    print('PASS: 4 template contracts, 24 eval rows, 10 synthetic trace checks')
    rows=list(csv.DictReader((root/'calls.csv').open()))
    seen=set()
    times=[]
    covered=set()
    failed=set()
    latest={}
    for r in rows:
        require(all(r.values()) and r['case'] in ids and r['run'] not in seen,'missing or duplicate run')
        seen.add(r['run'])
        require(r['result'] in ('PASS','FAIL','BLOCKED'), 'result')
        if r['result']=='BLOCKED':
            continue
        try:
            audit(r['events'])
            if r['result']=='PASS':
                scenario(r['case'],r['events'])
        except ValueError as err:
            print(r['run'],err)
            if r['release']==version:
                failed.add(r['run'])
        if r['release']==version and (r['channel']=='web' or (r['channel']=='web-copy' and r['case'] in ['T09','T10'])):
            latest[r['case']]=r
            if r['channel']=='web-copy':
                continue
            if r['latency_ms']!='NA':
                value=float(r['latency_ms'])
                require(math.isfinite(value) and value>=0,'invalid latency')
                times.append(value)
    for case,row in latest.items():
        if row['result']=='PASS':
            covered.add(case)
        else:
            failed.add(row['run'])
    print('Current web release',version,'missing',sorted(set(ids[:12])-covered))
    print('Measured n',len(times),'median/worst ms', (statistics.median(times),max(times)) if times else 'unmeasured')
    print('Review flags',sorted(failed), '• human audio, evidence and access review always required')
    if failed or not set(ids[:12])<=covered or len(times)<10:
        print('HOLD • incomplete or flagged evidence')
        return 2
    return 0

if __name__=='__main__':
    version=sys.argv[1] if len(sys.argv)>1 else 'v1'
    sys.exit(check())
