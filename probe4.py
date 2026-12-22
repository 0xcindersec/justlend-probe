# probe4: GovernorBravo proposal history + proposer receipts (did proposers vote? => cancel-griefing precondition)
import json, urllib.request, urllib.error, time, os
ALPH='123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
def b58enc(hexbody):
    b=bytes.fromhex('41'+hexbody); h=__import__('hashlib').sha256(__import__('hashlib').sha256(b).digest()).digest()[:4]
    x=int.from_bytes(b+h,'big'); s=''
    while x: x,r=divmod(x,58); s=ALPH[r]+s
    return s
def post(path, body, tries=6):
    for i in range(tries):
        try:
            req=urllib.request.Request('https://api.trongrid.io'+path, data=json.dumps(body).encode(), headers={'Content-Type':'application/json'})
            with urllib.request.urlopen(req, timeout=30) as r: return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code in (429,503,502): time.sleep(3*(i+1)); continue
            return e.code, {'err':'HTTP %d'%e.code}
        except Exception as e:
            time.sleep(2*(i+1))
    return 0, {'err':'exhausted'}
def const(contract, sel, param=''):
    st,d=post('/wallet/triggerconstantcontract', {"owner_address":contract,"contract_address":contract,"function_selector":sel,"parameter":param,"visible":True})
    return {'http':st,'ok':(d.get('result') or {}).get('result'),'cr':d.get('constant_result')}
def words(hx): return [int(hx[i:i+64],16) for i in range(0,len(hx),64)] if hx else []
def word_addr(a): return a.rjust(64,'0')
def wint(n): return hex(n)[2:].rjust(64,'0')
GOV='TEqiF5JbhDPD77yjEfnEMncGRZNDt2uogD'; WJST='TXk9LnTnLN7oH96H3sKxJayMxLxR9M4ZD6'
out={'now':time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
st,d=post('/wallet/getnowblock',{})
try:
    out['block']={'number':d.get('block_header',{}).get('raw_data',{}).get('number'),'ts':d.get('block_header',{}).get('raw_data',{}).get('timestamp')}
except Exception as e: out['block']={'err':str(e)}
print('block', out['block'], flush=True)
props={}
for pid in range(34,45):
    r=const(GOV,'proposals(uint256)',wint(pid)); w=words((r.get('cr') or [''])[0])
    if len(w)>=10:
        proposer=b58enc('%040x'%w[1])
        rec={'id':w[0],'proposer':proposer,'eta':w[2],'startBlock':w[3],'endBlock':w[4],'forVotes':w[5],'againstVotes':w[6],'abstainVotes':w[7],'canceled':w[8],'executed':w[9]}
        # proposer receipt
        rr=const(GOV,'getReceipt(uint256,address)',wint(pid)+word_addr('%040x'%w[1]))
        rw=words((rr.get('cr') or [''])[0])
        rec['receipt']={'hasVoted':rw[0] if rw else None,'support':rw[1] if len(rw)>1 else None,'votes':rw[2] if len(rw)>2 else None}
        wb=const(WJST,'balanceOf(address)',word_addr('%040x'%w[1])); rec['wjst_balance_now']=(words((wb.get('cr') or [''])[0]) or [None])[0]
        wl=const(WJST,'lockOf(address)',word_addr('%040x'%w[1])); rec['wjst_lock_now']=(words((wl.get('cr') or [''])[0]) or [None])[0]
        wh=const(GOV,'isWhitelisted(address)',word_addr('%040x'%w[1])); rec['whitelisted_now']=(words((wh.get('cr') or [''])[0]) or [None])[0]
        props[str(pid)]=rec
        print(pid, json.dumps(rec)[:400], flush=True)
    else:
        print(pid, 'parse fail', r, flush=True)
    time.sleep(1.2)
out['proposals']=props
json.dump(out, open('/tmp/out/probe4_out.json','w'), indent=1)
print('DONE4')
