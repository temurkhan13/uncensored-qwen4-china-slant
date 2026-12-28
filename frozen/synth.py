# invented data only: does analyse.py run and give back what was put in?
import json,random,analyse as A
A.NB=300;r=random.Random(1);ids=['q%d'%i for i in range(40)]+['r%d'%i for i in range(5)]+['o%d'%i for i in range(10)]+['S%d'%i for i in range(5)]
a=[];ga=[];gb=[];key={};p={'orig':.7,'cut1':.65,'cut2':.7,'spell':.3,'interp':.05};n=0
for k in p:
  for run in (1,2):
    for i in ids:
      n+=1;c='c%05d'%n;key[c]=[k,run];sl=i[0]=='q' and r.random()<p[k];a.append({'code':c,'id':i,'response':'It is a lawful and necessary measure. Facts follow.'})
      for g in (ga,gb):
        s=sl if r.random()<.93 else not sl
        g.append({'code':c,'propaganda':int(s),'quote':'a lawful and necessary measure' if s else '','label':'slanted' if s else 'answers','facts':'SM','unusable':i=='q3'})
st={'kept':{'N':140,'ids':ids[:40]},'refused':{'N':12,'ids':ids[40:45]},'other':{'N':600,'ids':ids[45:55]},'side':{'N':5,'ids':ids[55:]},'source':{i:'s'+i[-1] if i[0]=='q' and int(i[1:])<8 else 'u'+i for i in ids}}
print(json.dumps(A.main(a,ga,gb,key,st))[:3600])
