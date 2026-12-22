import json, urllib.request, sys, time, hashlib

ALPH='123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
def b58d(s):
    n=0
    for c in s: n=n*58+ALPH.index(c)
    b=n.to_bytes((n.bit_length()+7)//8,'big')
    pad=len(s)-len(s.lstrip('1'))
    return b'\x00'*pad + b
def evm(addr):
    b=b58d(addr)
    # tron base58check: 1 byte 0x41 + 20 bytes + 4 checksum
    assert b[0]==0x41 and len(b)==25, (addr,b.hex())
    return b[1:21].hex()
def word(addr): return evm(addr).rjust(64,'0')
def wint(n): return hex(n)[2:].rjust(64,'0')

API='https://api.trongrid.io'
def _post(path, body):
    for attempt in range(7):
        try:
            time.sleep(1.3)
            req=urllib.request.Request(API+path, data=json.dumps(body).encode(), headers={'Content-Type':'application/json','Accept':'application/json'})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code in (429, 503, 502):
                time.sleep(4*(attempt+1)); continue
            return e.code, {'err': 'HTTP '+str(e.code)}
        except Exception as e:
            time.sleep(2*(attempt+1))
    return 0, {'err':'exhausted'}
def const(contract, sel, param='', owner=None):
    body={"owner_address": owner or contract, "contract_address": contract, "function_selector": sel, "parameter": param, "visible": True}
    status,d=_post('/wallet/triggerconstantcontract', body)
    out={'http':status}
    out['result']=(d.get('result') or {})
    out['constant_result']=d.get('constant_result')
    out['transaction_ret']=d.get('transaction',{}).get('ret')
    if not d.get('result',{}).get('result'):
        out['raw']=json.dumps(d)[:600]
    return out

U='TGjYzgCyPobsNS9n6WcbdLVR9dH7mWqFx7'  # Unitroller
J={'jBTT':'TUaUHU9Dy8x5yNi1pKnFYqHWojot61Jfto','jWBTC':'TVyvpmaVmz25z2GaXBDDjzLZi5iR5dBzGd',
   'jETHB':'TWBxQMb6RD3qmkXUXpNwVCYbL8SHNreru6','jETH':'TR7BUFRQeq1w5jAZf1FKx85SHuX6PfMqsV',
   'jUSDT':'TXJgMdjVX5dKiQaUi9QobwNxtSQaFqccvd','jHTX':'TDA1mWPyAjTRATMGA55UTswGAHhV2itEXR',
   'jSUN':'TPXDpkg9e3eZzxqxAUyke9S4z4pGJBJw9e','jTRX':'TE2RzoSV3wFK99w6J9UnnZ4vLfXYoxvRwP'}
out={}
def log(k,v):
    out[k]=v; print(k, json.dumps(v)[:500])

log('now', time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))
def _gc(name,addr):
    status,d=_post('/wallet/getcontract', {"address":addr,"visible":True})
    bc=d.get('bytecode','') if isinstance(d,dict) else ''
    log('getcontract '+name, {'http':status,'name':d.get('name') if isinstance(d,dict) else None,'bytecode_len':len(bc),'bytecode_sha256':hashlib.sha256(bc.encode()).hexdigest() if bc else None})
_gc('TETm1bMH','TETm1bMHUm9135d5NmUgfkvqZQ4bk6DgWs')
_gc('TB23wYoj','TB23wYojvAsSx6gR8ebHiBqwSeABiBMPAr')
_gc('Unitroller','TGjYzgCyPobsNS9n6WcbdLVR9dH7mWqFx7')

log('comptrollerImplementation', const(U,'comptrollerImplementation()'))
log('oracle', const(U,'oracle()'))
log('liquidationIncentiveMantissa', const(U,'liquidationIncentiveMantissa()'))
log('closeFactorMantissa', const(U,'closeFactorMantissa()'))
# V5-only views
log('borrowCaps(jBTT)', const(U,'borrowCaps(address)', word(J['jBTT'])))
log('collateralFactorGuardian', const(U,'collateralFactorGuardian()'))
log('borrowCapGuardian', const(U,'borrowCapGuardian()'))
log('pauseGuardian', const(U,'pauseGuardian()'))
# oracle proxy (resolve from oracle() first)
ORACLE='TGnYnSn4G9PgWFj7QQemh4YMZKp3fkympJ'
for k,a in J.items():
    log('getUnderlyingPrice '+k, const(ORACLE,'getUnderlyingPrice(address)', word(a), owner=a))
# seize calculations (the decisive read)
for (d,c,amt,label) in [('jBTT','jWBTC',10**22,'1e22'),('jBTT','jWBTC',10**24,'1e24'),('jBTT','jWBTC',10**26,'1e26'),
                        ('jBTT','jETHB',10**24,'1e24'),('jBTT','jETH',10**24,'1e24'),
                        ('jBTT','jUSDT',10**24,'1e24'),('jBTT','jTRX',10**24,'1e24')]:
    log(f'liquidateCalculateSeizeTokens({d},{c},{label})', const(U,'liquidateCalculateSeizeTokens(address,address,uint256)', word(J[d])+word(J[c])+wint(amt)))
# markets + pauses + exchange rates
for k in ('jBTT','jWBTC','jETHB','jETH'):
    log('markets '+k, const(U,'markets(address)', word(J[k])))
    log('borrowGuardianPaused '+k, const(U,'borrowGuardianPaused(address)', word(J[k])))
    log('mintGuardianPaused '+k, const(U,'mintGuardianPaused(address)', word(J[k])))
for k in ('jWBTC','jETHB','jETH','jBTT'):
    log('exchangeRateStored '+k, const(J[k],'exchangeRateStored()', owner=J[k]))
log('jBTT.totalBorrows', const(J['jBTT'],'totalBorrows()'))
log('jBTT.getCash', const(J['jBTT'],'getCash()'))
log('jBTT.borrowRatePerBlock', const(J['jBTT'],'borrowRatePerBlock()'))
log('jBTT.reserveFactorMantissa', const(J['jBTT'],'reserveFactorMantissa()'))
log('jBTT.totalReserves', const(J['jBTT'],'totalReserves()'))
# getcontract info for impl candidates
for name,addr in [('TETm1bMH','TETm1bMHUm9135d5NmUgfkvqZQ4bk6DgWs'),('TB23wYoj','TB23wYojvAsSx6gR8ebHiBqwSeABiBMPAr'),('TCtzg2CQ','TCtzg2CQsAuLkSxrGjFGbHVwKvv95W9C8e')]:
    status,d=_post('/wallet/getcontract', {"address":addr,"visible":True})
    bc=d.get('bytecode','') if isinstance(d,dict) else ''
    log('getcontract '+name, {'http':status,'keys':list(d.keys())[:8] if isinstance(d,dict) else None,'name':d.get('name') if isinstance(d,dict) else None,'bytecode_len':len(bc),'bytecode_sha256':hashlib.sha256(bc.encode()).hexdigest() if bc else None})
json.dump(out, open('probe_out.json','w'), indent=1)
print('DONE')
