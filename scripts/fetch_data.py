#!/usr/bin/env python3
"""Fetch US macro series and write data.json. Sources: Yahoo Finance, BLS, NY Fed."""
import json, urllib.request, datetime, sys
UA={"User-Agent":"Mozilla/5.0"}
def get(url):
    req=urllib.request.Request(url,headers=UA)
    with urllib.request.urlopen(req,timeout=60) as r: return r.read()
def yahoo(sym,rng,interval):
    import urllib.parse
    u=f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(sym)}?range={rng}&interval={interval}"
    d=json.loads(get(u))["chart"]["result"][0]
    ts=d["timestamp"]; q=d["indicators"]["quote"][0]; out=[]
    for i,t in enumerate(ts):
        if q["close"][i] is None: continue
        date=datetime.datetime.fromtimestamp(t,datetime.timezone.utc).strftime("%Y-%m-%d")
        out.append([date,q["open"][i],q["high"][i],q["low"][i],q["close"][i]])
    return out
def bls(series):
    now=datetime.date.today(); rows=[]
    for start in range(2000,now.year+1,10):
        end=min(start+9,now.year)
        u=f"https://api.bls.gov/publicAPI/v2/timeseries/data/{series}?startyear={start}&endyear={end}"
        d=json.loads(get(u))
        for r in d["Results"]["series"][0]["data"]:
            if r["period"].startswith("M") and r["period"]!="M13" and r["value"] not in ("-",""):
                rows.append((f"{r['year']}-{r['period'][1:]}",float(r["value"])))
    return sorted(set(rows))
def policy():
    now=datetime.date.today(); monthly={}
    for y in range(2000,now.year+1):
        u=f"https://markets.newyorkfed.org/api/rates/unsecured/effr/search.json?startDate={y}-01-01&endDate={y}-12-31&type=rate"
        try: d=json.loads(get(u))
        except Exception as e: print("policy",y,e,file=sys.stderr); continue
        for r in sorted(d.get("refRates",[]),key=lambda x:x["effectiveDate"]):
            if r.get("targetRateTo") is not None:
                monthly[r["effectiveDate"][:7]]=r["targetRateTo"]
    return [[k,v] for k,v in sorted(monthly.items())]
def monthly_close(daily):
    m={}
    for row in daily: m[row[0][:7]]=row
    return [[k,v[1],v[2],v[3],v[4]] for k,v in sorted(m.items())]
def main():
    data={"updated":datetime.datetime.now(datetime.timezone.utc).isoformat(),"series":{}}
    for key,sym in [("spx","^GSPC"),("us10y","^TNX"),("oil","CL=F")]:
        daily=yahoo(sym,"10y","1d"); long=yahoo(sym,"max","1mo")
        data["series"][key]={"daily":daily,"monthly":[[r[0][:7],r[1],r[2],r[3],r[4]] for r in long]}
        print(key,len(daily),len(long))
    cpi=bls("CUSR0000SA0"); idx=dict(cpi); yoy=[]
    for k,v in cpi:
        y,m=map(int,k.split("-")); prev=f"{y-1}-{m:02d}"
        if prev in idx: yoy.append([k,round((v/idx[prev]-1)*100,3)])
    data["series"]["cpi"]={"monthly":yoy}
    data["series"]["unrate"]={"monthly":[[k,v] for k,v in bls("LNS14000000")]}
    data["series"]["policy"]={"monthly":policy()}
    with open("data.json","w") as f: json.dump(data,f,separators=(",",":"))
    print("wrote data.json",data["updated"])
if __name__=="__main__": main()
