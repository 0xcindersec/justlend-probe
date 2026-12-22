import json, urllib.request, urllib.error, time, os
def get(url, timeout=25, tries=2):
    last='none'
    for i in range(tries):
        try:
            req=urllib.request.Request(url, headers={'Accept':'application/json','User-Agent':'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            try: return e.code, e.read()[:1500]
            except: return e.code, b''
        except Exception as e:
            last=str(e); time.sleep(2)
    return 0, last.encode()
ADDRS={'TETm1bMH_live_comptroller':'TETm1bMHUm9135d5NmUgfkvqZQ4bk6DgWs',
       'TUeNh9Bs_live_gov':'TUeNh9BsYK44XePmFAuKZWg2rJuU7bSt5u',
       'TCtzg2_scoped_comptroller':'TCtzg2CQsAuLkSxrGjFGbHVwKvv95W9C8e',
       'TGnYn_live_oracle_proxy':'TGnYnSn4G9PgWFj7QQemh4YMZKp3fkympJ',
       'TMiNC_live_oracle_impl':'TMiNCmvD3zdsv6mk7niBU6NPBzVNjYMQTV',
       'TH3x5Eq_BTT_delegate':'TH3x5EqLnPduHNX41MaCCb2UfnfFMLuYwe',
       'TUx4cV8_wstUSDT_delegate':'TUx4cV8FQNR5W4FhtF7mHZwaJMoco2464o',
       'TCyNbCip_sTRX_delegate':'TCyNbCipGbAybb8rG4aatEoEnfuYpVYCPP',
       'TRo2exz_USD1_delegate':'TRo2exz6ZHn6W3Ey3G93FnzhWvjLPUcR2B'}
os.makedirs('/tmp/out/raw', exist_ok=True)
out={}
for nm,a in ADDRS.items():
    rec={}
    for label,url in [
        ('apilist_contract','https://apilist.tronscanapi.com/api/contract?contract='+a),
        ('apilist_contract_v2','https://apilist.tronscanapi.com/api/contracts/'+a),
        ('apilist_detail','https://apilist.tronscanapi.com/api/contract/detail?contract='+a),
        ('trongrid_getcontract','https://api.trongrid.io/wallet/getcontract'),
    ]:
        if label=='trongrid_getcontract':
            try:
                body=json.dumps({"value": a, "visible": True}).encode()
                req=urllib.request.Request(url, data=body, headers={'Content-Type':'application/json'})
                with urllib.request.urlopen(req, timeout=25) as r: st=r.status; b=r.read()
            except urllib.error.HTTPError as e: st=e.code; b=e.read()[:1500]
            except Exception as e: st=0; b=str(e).encode()
        else:
            st,b=get(url)
        rec[label+'_http']=st
        open(f'/tmp/out/raw/{nm}__{label}.txt','wb').write(b[:400000])
        rec[label+'_len']=len(b)
        rec[label+'_head']=b[:180].decode('utf8','replace')
        time.sleep(1.2)
    out[nm]=rec
    print(nm, json.dumps(rec)[:700], flush=True)
json.dump(out, open('/tmp/out/probe3b_out.json','w'), indent=1)
print('DONE3B')
