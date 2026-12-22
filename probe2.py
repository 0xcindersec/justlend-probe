
import json, urllib.request, urllib.error, sys, time, hashlib
ALPH='123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
def b58d(s):
    n=0
    for c in s: n=n*58+ALPH.index(c)
    b=n.to_bytes((n.bit_length()+7)//8,'big'); pad=len(s)-len(s.lstrip('1'))
    return b'\x00'*pad+b
def evm(a):
    b=b58d(a); assert b[0]==0x41 and len(b)==25, (a,b.hex()); return b[1:21].hex()
def word(a): return evm(a).rjust(64,'0')
def wint(n): return hex(n)[2:].rjust(64,'0')
API='https://api.trongrid.io'
def _post(path, body):
    for attempt in range(7):
        try:
            time.sleep(1.25)
            req=urllib.request.Request(API+path, data=json.dumps(body).encode(), headers={'Content-Type':'application/json','Accept':'application/json'})
            with urllib.request.urlopen(req, timeout=30) as r: return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code in (429,503,502): time.sleep(4*(attempt+1)); continue
            return e.code, {'err':'HTTP '+str(e.code)}
        except Exception as e:
            time.sleep(2*(attempt+1))
    return 0, {'err':'exhausted'}
def const(contract, sel, param='', owner=None):
    body={"owner_address": owner or contract, "contract_address": contract, "function_selector": sel, "parameter": param, "visible": True}
    st,d=_post('/wallet/triggerconstantcontract', body)
    out={'http':st,'result':(d.get('result') or {}),'constant_result':d.get('constant_result'),'transaction_ret':d.get('transaction',{}).get('ret')}
    if not d.get('result',{}).get('result'): out['raw']=json.dumps(d)[:400]
    return out
out={}
def log(k,v): out[k]=v; print(k, json.dumps(v)[:420])
log('now', time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))
U='TGjYzgCyPobsNS9n6WcbdLVR9dH7mWqFx7'
PROXY='TGnYnSn4G9PgWFj7QQemh4YMZKp3fkympJ'
IMPL='TMiNCmvD3zdsv6mk7niBU6NPBzVNjYMQTV'
GOV='TEqiF5JbhDPD77yjEfnEMncGRZNDt2uogD'
TL='TRWNvb15NmfNKNLhQpxefFz7cNjrYjEw7x'
WJST='TXk9LnTnLN7oH96H3sKxJayMxLxR9M4ZD6'
for sel in ['v1PriceOracle()','guardian()','cEthAddress()','cUsdcAddress()','cUsdtAddress()','cSaiAddress()','cDaiAddress()','saiPrice()','isPriceOracle()']:
    log('proxy.'+sel, const(PROXY, sel))
for sel in ['poster()','paused()','maxSwing()','numBlocksPerPeriod()','anchorAdmin()','pendingAnchorAdmin()','readers(address)','anchors(address)']:
    if 'address' in sel:
        for nm,a in [('addr1','1111111111111111111111111111111114oLvT2'),('USDT','TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t'),('BTT','TAFjULxiVgT4qWk6UZwjqwZXTSaGaqnVp4'),('WBTC','TYhWwKpw43ENFWBTGpzLHn3882f2au7SMi')]:
            log('impl.'+sel+' '+nm, const(IMPL, sel, word(a) if nm!='addr1' else '00'*31+'01'))
    else:
        log('impl.'+sel, const(IMPL, sel))
for nm,a in [('addr1','1111111111111111111111111111111114oLvT2'),('addr2','1111111111111111111111111111111114oLvT3')]:
    pass
log('impl.assetPrices addr1', const(IMPL,'assetPrices(address)','00'*31+'01'))
log('impl.assetPrices addr2', const(IMPL,'assetPrices(address)','00'*31+'02'))
for nm,und in [('USDT','TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t'),('USDD','TXDk8mbtRbXeYuMNS83CfKPaYYT8XWv9Hz'),('BTT','TAFjULxiVgT4qWk6UZwjqwZXTSaGaqnVp4'),('WBTC','TYhWwKpw43ENFWBTGpzLHn3882f2au7SMi')]:
    log('impl.assetPrices '+nm, const(IMPL,'assetPrices(address)',word(und)))
for sel in ['implementation()','admin()','pendingAdmin()','proposalCount()','votingPeriod()','votingDelay()','proposalThreshold()','quorumVotes()','wjst()','timelock()','whitelistGuardian()']:
    log('gov.'+sel, const(GOV, sel))
for sel in ['delay()','GRACE_PERIOD()','admin()','pendingAdmin()']:
    log('timelock.'+sel, const(TL, sel))
for sel in ['_owner()','jstAddress()','governorAlpha()','totalSupply()','totalLocked()']:
    log('wjst.'+sel, const(WJST, sel))
log('comptroller.getAllMarkets', const(U,'getAllMarkets()'))
MARKETS={"jTRX": {"delegator": "TE2RzoSV3wFK99w6J9UnnZ4vLfXYoxvRwP", "underlying": None}, "jUSDT": {"delegator": "TXJgMdjVX5dKiQaUi9QobwNxtSQaFqccvd", "underlying": "TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t"}, "jUSDD": {"delegator": "TKFRELGGoRgiayhwJTNNLqCNjFoLBh3Mnf", "underlying": "TXDk8mbtRbXeYuMNS83CfKPaYYT8XWv9Hz"}, "jUSD1": {"delegator": "TBEKggwqFkrc4KckQVR9BLucAmQugafEZf", "underlying": "TPFqcBAaaUMCSVRCqPaQ9QnzKhmuoLR6Rc"}, "jTUSD": {"delegator": "TSXv71Fy5XdL3Rh2QfBoUu3NAaM4sMif8R", "underlying": "TUpMhErZL2fhh4sVNULAbNKLokS4GjC1F4"}, "jwstUSDT": {"delegator": "TD5SdLw5scR6mXgyMK2xKrFJpauDjpKqrW", "underlying": "TGkxzkDKyMeq2T7edKnyjZoFypyzjkkssq"}, "jsTRX": {"delegator": "TJQ9rbVe9ei3nNtyGgBL22Fuu2xYjZaLAQ", "underlying": "TU3kjFuhtEo42tsCBtfYUAZxoqQ4yuSLQ5"}, "jBTC": {"delegator": "TLeEu311Cbw63BcmMHDgDLu7fnk9fqGcqT", "underlying": "TN3W4H6rK2ce4vX9YnFQHwKENnHjoxb3m9"}, "jWBTC": {"delegator": "TVyvpmaVmz25z2GaXBDDjzLZi5iR5dBzGd", "underlying": "TYhWwKpw43ENFWBTGpzLHn3882f2au7SMi"}, "jETH": {"delegator": "TR7BUFRQeq1w5jAZf1FKx85SHuX6PfMqsV", "underlying": "THb4CqiFdwNHsWsQCs4JhzwjMWys4aqCbF"}, "jETHB": {"delegator": "TWBxQMb6RD3qmkXUXpNwVCYbL8SHNreru6", "underlying": "TRFe3hT5oYhjSZ6f3ji5FJ7YCfrkWnHRvh"}, "jSUN": {"delegator": "TPXDpkg9e3eZzxqxAUyke9S4z4pGJBJw9e", "underlying": "TSSMHYeV2uE9qYH95DqyoCuNCzEL1NvU3S"}, "jJST": {"delegator": "TWQhCXaWz4eHK4Kd1ErSDHjMFPoPc9czts", "underlying": "TCFLL5dx5ZJdKnWuesXxi1VPwjLVmWZZy9"}, "jWIN": {"delegator": "TRg6MnpsFXc82ymUPgf5qbj59ibxiEDWvv", "underlying": "TLa2f6VPqDgRE67v1736s7bJ8Ray5wYjU7"}, "jBTT": {"delegator": "TUaUHU9Dy8x5yNi1pKnFYqHWojot61Jfto", "underlying": "TAFjULxiVgT4qWk6UZwjqwZXTSaGaqnVp4"}, "jNFT": {"delegator": "TFpPyDCKvNFgos3g3WVsAqMrdqhB81JXHE", "underlying": "TFczxzPhnThNSqr5by8tvxsdCFRRz6cPNq"}, "jHTX": {"delegator": "TDA1mWPyAjTRATMGA55UTswGAHhV2itEXR", "underlying": "TUPM7K8REVzD2UdV4R5fe5M8XbnR2DdoJ6"}, "jU": {"delegator": "TMz7vmyqoq4WKDiztrZpjAZPnzE9XgXaK4", "underlying": "TFNirp6PbqYE1ZTtWuCMUKJWLNZkoCoeFJ"}, "jUSDCOLD": {"delegator": "TNSBA6KvSvMoTqQcEgpVK7VhHT3z7wifxy", "underlying": "TLZSucJRjnqBKwvQz6n5hd29gbS4P7u7w8"}, "jUSDDOLD": {"delegator": "TX7kybeP6UwTBRHLNPYmswFESHfyjm9bAS", "underlying": "TPYmHEhy5n8TCEfYGqW2rPxsghSfzghPDn"}, "jBUSDOLD": {"delegator": "TLHASseQymmpGQdfAyNjkMXFTJh8nzR2x2", "underlying": "TMz2SWatiAtZVVcH2ebpsbVtYwUPT9EdjH"}, "jSUNOLD": {"delegator": "TGBr8uh9jBVHJhhkwSJvQN2ZAKzVkxDmno", "underlying": "TKkeiboTkxXKJpbmVFbv4a8ov5rAfRDMf9"}, "jUSDJ": {"delegator": "TL5x9MtSnDy537FXKx53yAaHRRNdg9TkkA", "underlying": "TMwFHYXLJaRUPeW6421aqXL4ZEzPRFGkGT"}, "jWBTT": {"delegator": "TUY54PVeH6WCcYCd6ZXXoBDsHytN9V5PXt", "underlying": "TKfjV9RNKJJCqPvBtK8L7Knykh7DNWvnYt"}}
for sym,m in MARKETS.items():
    log('getUnderlyingPrice '+sym, const(PROXY,'getUnderlyingPrice(address)',word(m['delegator']), owner=m['delegator']))
log('getAllMarkets raw', const(U,'getAllMarkets()'))

for sym,m in MARKETS.items():
    a=m['delegator']
    log('markets '+sym, const(U,'markets(address)',word(a)))
    log('borrowCaps '+sym, const(U,'borrowCaps(address)',word(a)))
    log('cfGuardianMarket '+sym, const(U,'collateralFactorGuardianMarkets(address)',word(a)))
    log('borrowPaused '+sym, const(U,'borrowGuardianPaused(address)',word(a)))
    log('mintPaused '+sym, const(U,'mintGuardianPaused(address)',word(a)))
for pid in (44,43,42,41,40):
    log('gov.state '+str(pid), const(GOV,'state(uint256)',wint(pid)))
log('gov.proposalCount2', const(GOV,'proposalCount()'))
log('comptroller.borrowCapGuardian', const(U,'borrowCapGuardian()'))
log('comptroller.pauseGuardian', const(U,'pauseGuardian()'))
log('comptroller.collateralFactorGuardian', const(U,'collateralFactorGuardian()'))

json.dump(out, open('probe2_out.json','w'), indent=1)
print('DONE2')
