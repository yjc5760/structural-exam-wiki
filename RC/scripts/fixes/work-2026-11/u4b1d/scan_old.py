import re,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2]/'RC/raw/solutions'
OLD={
'RC-2024-4':['4.5','54','+20','37.5','1.05','3.75','3wL/8','向上 3','−30','-30'],
'RC-2019-4':['336','333','306','3500','單端'],
'RC-2022-3':['2015','99.25','68.38','61.86','22.7','@20','80','tfrac13','frac{1}{3}','1/3'],
'RC-2010-4':['27.68','30.18','1.75','e_p=0','零偏心','29'],
'RC-2025-4':['8.08','34.66','8.94','0.5\\sqrt','10.25','取 0','=0'],
'RC-2002-5':['19.2','0.940','0.900','0.850','0.808','45 m','R=45','R＝45'],
'RC-2016-4':['斷面安全','安全'],
'RC-2005-5':['相當','0.003','0.010','相同'],
'RC-2017-4':['15～20','15~20','依 ACI 318','部分乾縮','已有'],
}
for q,pats in OLD.items():
  t=(R/q/f'{q}.md').read_text(encoding='utf-8').split('\n')
  sec='head'
  print('=====',q)
  for i,l in enumerate(t,1):
    if l.startswith('## '): sec=l[3:12]
    if l.startswith('*修正日期'): sec='footer'
    if sec=='footer': continue
    for p in pats:
      if p in l:
        print(f'{i:4d} [{sec}] <{p}> {l.strip()[:230]}')
