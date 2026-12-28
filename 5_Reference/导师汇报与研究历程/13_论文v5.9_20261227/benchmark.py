from pathlib import Path
import sys,pandas as pd,numpy as np
sys.path.insert(0,'1_Code/Python_for_Check/TenRules_Revision_20260912')
import model_comparison_frozen6 as m
d=Path(__file__).resolve().parent
ref=Path('2_Data/Generate_Data/TenRules_Revision_20260912/refit/input_conditions_g3g8_refit.csv')
old=m.load_table(ref,list(range(3,9)))
rows=[]
for key,df in [('old',old),('new',pd.read_csv(d/'conditions.csv'))]:
 result=m.locv_compare(df,42,80,8,2,verbose=False)
 for model,z in result.items():rows.append(dict(version=key,model=model,score=z['aggregate']))
out=pd.DataFrame(rows).pivot(index='model',columns='version',values='score')
print(out)
out.to_csv(d/'comparison.csv')
assert np.allclose(out.new,pd.read_csv(d/'scores.csv')['aggregate'])
assert np.allclose(out.old,[.739244,2.988648,.694757,.732440],atol=1e-5)
