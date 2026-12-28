from pathlib import Path
import docx,fitz,re
from PIL import Image,ImageDraw
d=Path(__file__).resolve().parent
f=Path('5_Reference/05_交付件')
doc=docx.Document(next(f.glob('毕业*v5.13*.docx')))
pdf=fitz.open(next(f.glob('*5.13*.pdf')))
print(len(doc.inline_shapes),len(doc.tables),len(pdf))
sheet=Image.new('RGB',(1200,144*((len(pdf)+11)//12)),'#aaa')
pages=[]
for i,page in enumerate(pdf):
 pix=page.get_pixmap(matrix=fitz.Matrix(.164,.164))
 x=i%12*100;y=i//12*144
 sheet.paste(Image.frombytes('RGB',(pix.width,pix.height),pix.samples),(x,y))
 ImageDraw.Draw(sheet).text((x,y),str(i+1),fill='red')
 pages.append(re.sub(r'\s+','',page.get_text()))
sheet.save(d/'pages.jpg',quality=90)
q=[z.text for z in doc.paragraphs if '\t' in z.text and z.text.split('\t')[-1].isdigit()]
print(q[:7],len(q))
n=next(i for i,s in enumerate(pages) if '第1章绪论' in s and i>6 and '当一个原本' in s)
errors=[]
for z in q[5:]:
 a,b=z.rsplit('\t',1);i=int(b)+n-1
 if re.sub(r'\s+','',a) not in pages[i]:errors.append((a,b))
print('errors',errors[:10],len(errors))
for term in ['26.8','60.6','75.9','27.1','61.4','表9-','图F-','研究五','0.695','0.732','16/18','错误!','15,749','26,841','重合','分档','0.668','5.224','3.687','15/18','7/18']:
 print(term,[i+1 for i,x in enumerate(pages) if term in x])
print('short',[(i+1,len(y)) for i,y in enumerate(pages) if len(y)<90])
for j,z in enumerate(q[:5],1):
 a,b=z.rsplit('\t',1)
 if re.sub(r'\s+','',a) not in pages[j] or int(b)!=([2,3,4,5,1][j-1]):errors.append(z)
print('errors including front',errors[:6]);assert not errors and len(q)==121 and len(doc.tables)==39 and len(doc.inline_shapes)==26
text=''.join(pages)
assert not re.findall(r'([图表]\d+-\d+)\1',text)
assert all(i in text for i in ['0.668','0.696','3.687','15/18','26,336','15,604'])
assert all(i not in text for i in ['0.695','0.732','16/18','15,749','26,841','错误!'])
assert all(z not in text for z in ['历史混合试次','历史比较使用旧版','G7、G8存在记录重合','收敛诊断与三种配置','6.81，两套'])
print('checked',len(q))




assert text.count('待补·')==3 and '第26.8' not in text and '第60.6' not in text

assert len(doc.tables[34].rows)==6 and len(doc.tables[35].rows)==5
assert len([p for p in doc.paragraphs if any(r.font.highlight_color for r in p.runs)])==3
for x in ['微信被试群','15元补偿','35.3ms','第27.1','第61.4','正式截止似然','一般匹配偏好']:assert x in text,x
ids=[i for i,x in enumerate(pages) if i>12 and ('待补·' in x or '第10章综合讨论' in x or '第11章结论' in x)]
print('pages',ids)
zz=[ids[0],*range(ids[1],ids[2]+1)]
for i in zz:print(i+1,pages[i][:46],pages[i][-40:])
for j in range(0,len(zz),3):
 out=Image.new('RGB',(1200,580),'white')
 for m,i in enumerate(zz[j:j+3]):
  pix=pdf[i].get_pixmap(matrix=fitz.Matrix(.82,.82),clip=fitz.Rect(55,57,541,764))
  out.paste(Image.frombytes('RGB',(pix.width,pix.height),pix.samples),(m*400,0))
 out.save(d/f'proof{j}.png')

