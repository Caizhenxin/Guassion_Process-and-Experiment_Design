from pathlib import Path
import pandas as pd,hashlib,sys
# 从脚本位置找项目根，不依赖盘符
raw=Path(__file__).resolve().parents[2]/'2_Data/Real_Data/UnExtact/raw'
files=sorted(raw.glob('EXP_data_group6*.csv'))
print(sys.version,pd.__version__,raw,len(files))
assert len(files)==10
Path('hashes.txt').write_text('\n'.join(hashlib.sha256(f.read_bytes()).hexdigest() for f in files))
d=pd.concat([pd.read_csv(f) for f in files],ignore_index=True)
print(d.stage.value_counts())
d=d[d.stage=='formal'].copy()
assert d.subjectID.nunique()==10 and not d.duplicated(['subjectID','trialID']).any()
assert (d[['groupID','P','T','W']].values==[6,120,.5,1.5]).all()
# 对奇数编号，圆形代表自己。偶数相反
is_self=(d.Shape=='circle')==(d.subjectID%2==1)
match=is_self==(d.Label=='self')
assert (d.groupby([d.subjectID,match]).CorrectKey.nunique()==1).all() and (d.groupby('subjectID').CorrectKey.nunique()==2).all()
assert (d.CorrectKey.eq('f') == (match == ((d.subjectID-1)%4).isin([0,3]))).all()
print(pd.crosstab(match,d.CorrectKey))
m=d[match].copy()
m['subj_idx']=pd.factorize(m.subjectID,sort=True)[0]
m['identity']=(m.Label=='self').astype(int)
m['missing']=m.RT.isna()
assert m.missing.equals(m.Response.isna())
x=m[~m.missing].copy()
assert x.Response.isin(['f','j']).all() and (x.Correct==(x.Response==x.CorrectKey)).all()
x['rt']=x.RT
x['response']=x.Correct.astype(int)
assert x.rt.between(.7,2).all()
cols=['subj_idx','identity','rt','response']
x[cols].to_csv('input.csv',index=False)
# 逐类展示一行，便于跟踪转换
m.groupby('Response',dropna=False).head(1)[['subj_idx','trialID','Shape','Label','CorrectKey','Response','RT','Correct','identity','missing']].to_csv('examples.csv',index=False)
a=m.groupby(['subj_idx','identity']).agg(total=('RT','size'),missing=('missing','sum'))
a=a.join(x.groupby(['subj_idx','identity']).agg(n=('rt','size'),accuracy=('response','mean'),median=('rt','median')))
assert len(a)==20 and a.n.min()>0
a.to_csv('audit.csv')
print(a.sum(numeric_only=True).iloc[:3],x.groupby('identity').agg(n=('rt','size'),correct=('response','sum'),acc=('response','mean'),median=('rt','median'),low=('rt','min'),high=('rt','max')))


