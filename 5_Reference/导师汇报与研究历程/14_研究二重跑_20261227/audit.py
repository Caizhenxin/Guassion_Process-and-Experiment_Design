import numpy as np,pandas as pd,sys,os,json
from pathlib import Path
base=Path(__file__).resolve().parent
root=base.parents[2]
d=base/sys.argv[1]
src=root/'2_Data/Generate_Data/Omission_Sensitivity'
a=pd.read_csv(d/'audit.csv')
def person(x):
    return sorted([tuple(sorted(map(tuple,part[['rt','identity','response']].round(8).to_numpy()))) for _,part in x.groupby('subj_idx')])
from collections import Counter
rows=[]
for g in range(1,9):
 for mode,folder in [('censor','censored'),('drop','drop_omission')]:
    old=pd.read_csv(next((src/folder).glob(f'*group{g}_*.csv')))
    new=pd.read_csv(d/f'{mode}{g}/input.csv')
    if mode=='censor':
        oc=old[old.omission==0]
        nc=new[new.omission==0]
        rate=old.omission.mean()*100
        nr=new.omission.mean()*100
    else:
        assert person(old)==person(oc) and person(new)==person(nc)
    match=sum((Counter(person(old))&Counter(person(new))).values())
    rows.append([g,mode,len(old),len(new),old.subj_idx.nunique(),new.subj_idx.nunique(),match,rate,nr])
out=pd.DataFrame(rows,columns=['g','method','old_trials','new_trials','old_n','new_n','same_records','old_om_pct','new_om_pct'])
out.to_csv(d/'source_change.csv',index=False)
print(out.to_string(index=False))

