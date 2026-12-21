from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from engine.workshop import TEMPLATES,run
f=TEMPLATES['bash-studio'].copy()
def check(inp):
 return run('bash',f['main.sh'],inp,files=f,entry='main.sh')
r=check('DATA\nA01:009\nA01:9\nA01:3\nBROKEN\nZ00:0')
assert r['stdout'].strip()=='2 9 1 1 1',r
r=check('CHECK\n')
assert r['stdout'].count('FAIL')==4,r
f['practice.sh']=f['ledger.sh']
r=check('CHECK\n')
assert r['status']=='OK' and r['stdout'].count('PASS')==4,r
print('PASS custom DATA, unfinished practice and completed CHECK')
