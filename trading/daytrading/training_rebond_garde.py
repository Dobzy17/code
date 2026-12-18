"""Day trading — exercice : garde-fous anti-effondrement pour le rebond en ordre limité, testés sur 7 cryptos normales et 2 effondrements (LUNA 2022, FTT 2022).
Usage : python3 trading/daytrading/training_rebond_garde.py
"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd
from daytrading.donnees import bougies

def sim(df, k=None, pause_days=7, crash=None):
    lo,opn,close=df.low.values,df.open.values,df.close.values; idx=df.index
    out={}; i=0; n=len(df); losses=0; until=None
    c7 = df.close.shift(672).to_numpy(dtype=float)  # 7 jours de bougies 15 min
    while i<n-9:
        if until is not None and idx[i]<until: i+=1; continue
        if crash and c7[i]==c7[i] and close[i]/c7[i]-1 < -crash: i+=1; continue
        lim=close[i]*0.96
        if lo[i+1]<lim*0.998:
            j=i+9; r=opn[j]/min(lim,opn[i+1])*0.999*0.9989-1; out[idx[i+1]]=r; i=j
            losses = losses+1 if r<0 else 0
            if k and losses>=k: until=idx[j]+pd.Timedelta(days=pause_days); losses=0
        else: i+=1
    return pd.Series(out,dtype=float)
tot=lambda s:(1+s).prod()-1
sets={'BTCUSDT':('2018-01-01','2026-12-17'),'ETHUSDT':('2018-01-01','2026-12-17'),'SOLUSDT':('2018-01-01','2026-12-17'),'BNBUSDT':('2018-01-01','2026-12-17'),
'XRPUSDT':('2018-01-01','2026-12-17'),'DOGEUSDT':('2018-01-01','2026-12-17'),'ADAUSDT':('2018-01-01','2026-12-17'),'LUNAUSDT':('2021-01-01','2022-05-31'),'FTTUSDT':('2022-01-01','2022-12-31')}
data={s:bougies(s,'15m',*v) for s,v in sets.items()}
lines=[]
for name,kw in [("aucune",{}),("pause 7j après 2 pertes",{"k":2}),("pause 7j après 3 pertes",{"k":3}),("pas d achat si −25 % sur 7 j",{"crash":0.25}),("pas d achat si −35 % sur 7 j",{"crash":0.35}),("−25 % sur 7 j + pause après 2 pertes",{"crash":0.25,"k":2})]:
    row=[]
    for s,df in data.items():
        r=sim(df,**kw)
        if s in('LUNAUSDT','FTTUSDT'): row.append(f"{s[:-4]} {tot(r):+.0%}")
        else: row.append(f"{s[:-4]} {tot(r[r.index<'2024']):+.0%}/{tot(r[r.index>='2024']):+.0%}")
    lines.append(name+" | "+" | ".join(row)); print(lines[-1])
Path(__file__).with_name("training_rebond_garde_results.md").write_text("# Garde-fous du rebond (avant 2024 / 2024-2026 ; LUNA et FTT sur leur effondrement)\n\n" + "\n".join("- " + l for l in lines) + "\n")
