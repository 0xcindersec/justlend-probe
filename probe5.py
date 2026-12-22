import json, urllib.request, urllib.error, time, sys
API='https://api.trongrid.io'
def get(path):
    for attempt in range(6):
        try:
            time.sleep(1.0)
            req=urllib.request.Request(API+path, headers={'Accept':'application/json'})
            with urllib.request.urlopen(req, timeout=40) as r: return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code in (429,503,502): time.sleep(3*(attempt+1)); continue
            return e.code, {'err':'HTTP '+str(e.code)}
        except Exception as e:
            time.sleep(2*(attempt+1))
    return 0, {'err':'exhausted'}
out={}
GOV='TEqiF5JbhDPD77yjEfnEMncGRZNDt2uogD'
WJST='TXk9LnTnLN7oH96H3sKxJayMxLxR9M4ZD6'
def events(contract, name=None, limit=200, fingerprint=None):
    path=f'/v1/contracts/{contract}/events?limit={limit}&only_confirmed=true'
    if name: path+='&event_name='+name
    if fingerprint: path+='&fingerprint='+fingerprint
    st,d=get(path)
    return st,d
# VoteCast on governor delegator
st,d=events(GOV,'VoteCast',200)
out['votecast_status']=st; out['votecast_keys']=list(d.keys()) if isinstance(d,dict) else None
data=d.get('data',[]) if isinstance(d,dict) else []
out['votecast_count']=len(data)
out['votecast_sample']=data[:2]
out['votecast_meta']=d.get('meta') if isinstance(d,dict) else None
votes=[]
for ev in data:
    r=ev.get('result') or {}
    votes.append({'block':ev.get('block_number'),'voter':r.get('voter'),'proposalId':r.get('proposalId'),'support':r.get('support'),'votes':r.get('votes')})
out['votes']=votes
# VoteAndLock on WJST
st2,d2=events(WJST,'VoteAndLock',200)
out['votelandlock_status']=st2
out['votelandlock_keys']=list(d2.keys()) if isinstance(d2,dict) else None
d2data=d2.get('data',[]) if isinstance(d2,dict) else []
out['votelandlock_count']=len(d2data)
out['votelandlock_sample']=d2data[:2]
out['votelandlock_meta']=d2.get('meta') if isinstance(d2,dict) else None
locks=[]
for ev in d2data:
    r=ev.get('result') or {}
    locks.append({'block':ev.get('block_number'),'src':r.get('src'),'proposalId':r.get('proposalId'),'support':r.get('support'),'sad':r.get('sad')})
out['locks']=locks
json.dump(out, open('probe5_out.json','w'), indent=1)
print('VOTES',len(votes),'LOCKS',len(locks))
for v in votes[:60]: print('V', v)
for l in locks[:60]: print('L', l)
print('META', out['votecast_meta'], out['votelandlock_meta'])
print('DONE5')
