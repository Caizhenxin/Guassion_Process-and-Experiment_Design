from pathlib import Path
import concurrent.futures as cf,hashlib,shutil,subprocess,json,sys,time
import pandas as pd,numpy as np
base=Path(__file__).resolve().parent
root=base.parents[2]
src=base.parent/'11_研究一修正与复算_20261227/结果/本地数据/正式试次.csv'
pkg=root/'1_Code/Python_for_Check/TenRules_Revision_20260912'
folder=base/(sys.argv[1] if len(sys.argv)>1 else 'run01')
assert folder.parent==base
folder.mkdir(exist_ok=False)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
image=subprocess.check_output(['docker','image','inspect','hcp4715/hddm','--format','{{.Id}}'],text=True).strip()
d=pd.read_csv(src)
assert len(d)==45240 and d.uid.nunique()==87
assert ((d.Shape==np.where(d.subjectID%2==0,'square','circle'))==(d.Label=='self')).equals(d.matched)
assert (d.CorrectKey==np.array(list('fjjf'))[(d.subjectID-1)%4]).equals(d.matched)
assert (d.Response==d.CorrectKey).equals(d.Correct==1)
assert d.RT.isna().equals(d.omission==1)
rows=[]
old=base.parent/'12_配置C修正_20261227/run01'
meta=json.loads((old/'run.json').read_text())
assert (meta['source'],meta['script'],meta['image'])==(sha(src),sha(pkg/'fit_one_hddm_chains.py'),image)
jobs=[]
for g in range(1,9):
    q=d[(d.groupID==g)&d.matched].sort_values(['subjectID','trialID'])
    assert q.source_group.eq(g if g<7 else g+1).all()
    assert q.groupby(['uid','Label']).size().eq(130).all()
    assert q.uid.nunique()==[11,11,10,11,11,10,12,11][g-1]
    x=pd.DataFrame(dict(subj_idx=pd.factorize(q.subjectID,sort=True)[0],rt=q.RT.fillna(q['T']+q.W),response=q.Correct.astype(int),identity=(q.Label=='self').astype(int),omission=q.omission))
    assert (x.rt>0).all() and x.loc[x.omission==1,'response'].eq(0).all()
    for method in ['censor','drop']:
        key=f'{method}{g}'
        loc=folder/key
        loc.mkdir()
        y=x if method=='censor' else x[x.omission.eq(0)]
        assert y.groupby(['subj_idx','identity']).ngroups==q.uid.nunique()*2
        assert (y.response==1).sum()==q.Correct.sum()
        y.to_csv(loc/'input.csv',index=False)
        existing=method=='censor' and g>=3
        if existing:
            pre=old/f'g{g}'
            assert sha(loc/'input.csv')==sha(pre/'input.csv')
            md=json.loads((pre/f'g{g}_refit_meta.json').read_text())
            assert [md[k] for k in ['p_outlier','chains','draws','burn','seed']]==[0,4,8000,2000,42]
            shutil.copyfile(pre/f'g{g}_refit_chains.npz',loc/'fit_chains.npz')
        else:
            shutil.copyfile(pkg/'fit_one_hddm_chains.py',loc/'fit.py')
            jobs.append(key)
        rows.append(dict(g=g,method=method,original=int(q.source_group.iloc[0]),n=q.uid.nunique(),trials=len(y),omitted=x.omission.sum(),errors=(x.response==0).sum()-x.omission.sum(),reused=existing,sha256=sha(loc/'input.csv')))
assert sum(r['trials'] for r in rows)==22620+15604
pd.DataFrame(rows).to_csv(folder/'audit.csv',index=False)
(folder/'run.json').write_text(json.dumps(dict(source=sha(src),script=sha(pkg/'fit_one_hddm_chains.py'),image=image,start=time.ctime()),indent=2))
def run(g):
    loc=folder/g
    cmd=['docker','run','--rm','--network=none','--cpus=4','--name',f'spe-om-{folder.name}-g{g}','-e','OPENBLAS_NUM_THREADS=1','-e','MKL_NUM_THREADS=1','-e','OMP_NUM_THREADS=1','-e','MPLBACKEND=Agg','-v',loc.as_posix()+':/work',image,'python','-u','/work/fit.py','--data','/work/input.csv','--out-dir','/work','--tag','fit','--p-outlier','0','--draws','8000','--burn','2000','--chains','4','--seed','42']
    with (loc/'fit.log').open('wb') as fh:
        ret=subprocess.run(cmd,stdout=fh,stderr=subprocess.STDOUT)
    print(g,ret.returncode,time.ctime(),flush=True)
    return ret.returncode
print(pd.DataFrame(rows).iloc[:,:8],flush=True)
with cf.ThreadPoolExecutor(max_workers=5) as ex:
    codes=list(ex.map(run,sorted(jobs,key=lambda k:-(folder/k/'input.csv').stat().st_size)))
sys.exit(max(codes))


