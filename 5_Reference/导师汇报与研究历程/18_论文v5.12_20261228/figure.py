from pathlib import Path
src=Path('5_Reference/05_交付件/图表审阅_v563/92_v57进度/04_重绘.py').read_text('utf-8-sig')
exec(src[src.index('from pathlib'):src.index('fig,ax=')].replace("here/'03-04_插图'","here"))
lit=pd.read_csv(here/'reference70.csv').rename(columns={'dRT':'dRT_mean','dACC':'dACC_mean'})
v=pd.read_csv(here/'experiment.csv')['mean']
assert len(lit)==70
exec(src[src.index('fig,axes='):src.index('hist=pd.')].replace('47.102627,9.4888','v[6],100*v[7]').replace('75.8664,7.236','lit.dRT_mean.median(),100*lit.dACC_mean.median()').replace('文献','参照').replace('他人','陌生人').replace('100*(vals<xval).mean()','100*((vals<xval).mean()+.5*(vals==xval).mean())'))

