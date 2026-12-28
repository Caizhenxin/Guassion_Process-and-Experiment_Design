from pathlib import Path
import pandas as pd,numpy as np,hashlib,runpy,sys,json,contextlib,io
from scipy import stats
d=Path(__file__).resolve().parent
root=d.parents[2]
db=root.parent/'SPE_Database'
backup=root.parent/'SPE_Database_backup'
external=backup/'Datasets/11_Practice-Effect/practice_effect_workflow.py'
pe=runpy.run_path(str(external))
folder=root/'2_Data/Real_Data/_spe_baseline'
def get(lib):
 fn=pe['find_logical_datasets'];fn.__globals__['DATA_ROOT']=lib/'1_Data'
 return fn()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

r=pd.read_csv(d/'reference71.csv')
out=[]
for lib in (db,backup):
 m=pd.read_csv(lib/'1_Data/Dataset_inf.csv',encoding_errors='replace')
 for t in r.itertuples():
  if (lib==backup)!=(t.study=='Zhang_2023_NeuroImage'):continue
  exp=t.dataset.split('_Exp')[-1]
  k=m[(m.Folder_Name==t.study)&(m.Exp.astype(str).str.lower()==exp.lower())]
  if not len(k):print(t.dataset,m[m.Folder_Name==t.study].Exp.tolist())
  def val(h):return '|'.join(k[h].dropna().astype(str).unique())
  out.append([t.dataset,lib.name,len(k),*[val(h) for h in ['DOI','PubType','Stim_Type','License','Valid_Subj']],t.nRT,t.nACC,t.label_diff,t.mixed])
  if t.study.startswith(('Wang_2016','Zhang_2023_Neuro','Liu_2023')):print(t.dataset,val('License'),val('Note')[:190])
a=pd.DataFrame(out,columns=['dataset','lib','index_rows','DOI','PubType','Stim_Type','License','index_valid','nRT','nACC','label_diff','mixed'])
a.to_csv(d/'sources.csv',index=False,encoding='utf-8-sig')
print(a.index_rows.value_counts(),a.Stim_Type.value_counts(),a.PubType.value_counts())

