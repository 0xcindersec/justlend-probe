# probe3: fetch verified source via TronScan API (from GH Actions runner) for live + scoped impls; get bytecode via TronGrid
import json, urllib.request, urllib.error, time, hashlib, os, re
ALPH='123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
def b58d(s):
    n=0
    for c in s: n=n*58+ALPH.index(c)
    b=n.to_bytes((n.bit_length()+7)//8,'big'); pad=len(s)-len(s.lstrip('1'))
    return b'\x00'*pad+b
def hex41(a):
    b=b58d(a); return b[:21].hex()
def get(url, headers=None, timeout=30, tries=3):
    for i in range(tries):
        try:
            req=urllib.request.Request(url, headers=headers or {'Accept':'application/json','User-Agent':'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            if e.code in (429,503,502): time.sleep(3*(i+1)); continue
            try: return e.code, e.read()[:2000]
            except: return e.code, b''
        except Exception as e:
            time.sleep(2*(i+1)); last=str(e)
    return 0, str(last).encode()
TARGETS={
 'TETm1bMH_comptroller_impl_LIVE':'TETm1bMHUm9135d5NmUgfkvqZQ4bk6DgWs',
 'TUeNh9Bs_gov_impl_docs':'TUeNh9BsYK44XePmFAuKZWg2rJuU7bSt5u',
 'TCiQTk_gov_impl_SCOPED':'TCiQTkxhzwSeXhRsNdHCvrxHRAvpjQn5Dt',
 'TCtzg2_comptroller_SCOPED':'TCtzg2CQsAuLkSxrGjFGbHVwKvv95W9C8e',
 'TB23wYoj_comptroller_docs':'TB23wYojvAsSx6gR8ebHiBqwSeABiBMPAr',
 'TGnYn_oracle_proxy_LIVE':'TGnYnSn4G9PgWFj7QQemh4YMZKp3fkympJ',
 'TMiNC_oracle_impl_LIVE':'TMiNCmvD3zdsv6mk7niBU6NPBzVNjYMQTV',
 'TCKp2_oracle_proxy_SCOPED':'TCKp2AzuhzV4B4Ahx1ej4mvQgHZ1kH7F7k',
 'TD8bq_oracle_SCOPED':'TD8bq1aFY8yc9nsD2rfqqJGDtkh7aPpEpr',
 'TEqiF5_gov_delegator':'TEqiF5JbhDPD77yjEfnEMncGRZNDt2uogD',
 'TXk9Ln_WJST':'TXk9LnTnLN7oH96H3sKxJayMxLxR9M4ZD6',
 'TRo2exz_USD1_delegate':'TRo2exz6ZHn6W3Ey3G93FnzhWvjLPUcR2B',
 'TUx4cV8_wstUSDT_delegate':'TUx4cV8FQNR5W4FhtF7mHZwaJMoco2464o',
 'TCyNbCip_sTRX_delegate':'TCyNbCipGbAybb8rG4aatEoEnfuYpVYCPP',
 'TH3x5Eq_BTT_delegate':'TH3x5EqLnPduHNX41MaCCb2UfnfFMLuYwe',
 'TDwUJqx_WBTC_delegate':'TDwUJqxB1962DSfKHWMnEu1sWMGGRvHDB5',
 'TLrEfG4_USDD_delegate':'TLrEfG4QCbax8MTYgZzmjj4gE8RPVNvUn4',
 'TS9fVh5_ETHB_delegate':'TS9fVh58y2RMDnpucGXkbfZhAJxmGafGqe',
 'TUaUHU9_BTT_delegator':'TUaUHU9Dy8x5yNi1pKnFYqHWojot61Jfto',
 'TVyvpma_WBTC_delegator':'TVyvpmaVmz25z2GaXBDDjzLZi5iR5dBzGd',
 'TJQ9rbV_sTRX_delegator':'TJQ9rbVe9ei3nNtyGgBL22Fuu2xYjZaLAQ',
 'TD5SdLw_wstUSDT_delegator':'TD5SdLw5scR6mXgyMK2xKrFJpauDjpKqrW',
 'TBEKggw_USD1_delegator':'TBEKggwqFkrc4KckQVR9BLucAmQugafEZf',
}
out={'now':time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'ts':{}}
os.makedirs('/tmp/out/src', exist_ok=True)
for name,addr in TARGETS.items():
    rec={'addr':addr}
    # 1) TronScan apilist (two hosts)
    for host in ['https://apilist.tronscanapi.com','https://apilist.tronscan.org']:
        st,body=get(host+'/api/contract?contract='+addr)
        rec[host+'_http']=st
        if st==200:
            try:
                j=json.loads(body)
                rec['ts_keys']=list(j.keys())[:40]
                rec['ts_name']=j.get('name') or j.get('contract_name')
                src=j.get('source_code') or j.get('code') or ''
                rec['ts_src_len']=len(src) if isinstance(src,str) else -1
                rec['ts_verified']=j.get('verify_status') if 'verify_status' in j else j.get('verified')
                rec['ts_abi_len']=len(json.dumps(j.get('abi','')))
                if isinstance(src,str) and len(src)>50:
                    open('/tmp/out/src/'+name+'.sol','w').write(src)
                rec['ts_sample']=json.dumps({k:(str(v)[:120] if k not in ('abi',) else '<abi>') for k,v in j.items()})[:600]
                break
            except Exception as e:
                rec['ts_parse_err']=str(e)[:200]; rec['ts_sample']=body[:300].decode('utf8','replace')
        time.sleep(1.0)
    out['ts'][name]=rec
    print(name, json.dumps({k:v for k,v in rec.items() if k!='ts_sample'})[:400], flush=True)
json.dump(out, open('/tmp/out/probe3_out.json','w'), indent=1)
print('DONE3')
