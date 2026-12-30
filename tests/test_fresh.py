"""python3 tests/test_fresh.py  -  the whole way of a fresh film without network and without a key: real sentences of three pages, a model played by mock_fresh.json.
Its first film is wrong in five ways and gets repaired, the second is right, the third is forbidden and must be dropped."""
import json,os,sys,tempfile
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R);os.environ['FRESH_MOCK']=R+'/tests/mock_fresh.json'
import fresh as F,topics as Q,check
d=tempfile.mkdtemp();F.F1,F.F2=d+'/a.json',d+'/b.json';X=json.load(open(R+'/tests/fresh_fixture.json'));F.hot=lambda n:X;F.fetch=lambda T:None;F.dossier=lambda x:[tuple(z) for z in x['dos']]
F.main();L=F.listing();assert [x['t'].split(':')[2] for x in L]==['jahmyr-gibbs','julian-quinones'],L
for x in L:
    f=Q.varied(x['t'],7);assert not check.film(f) and f['no']==7 and x['fresh'];F.remember(f)
# the same film again is recognised, and each kind of lie is caught
f=F.get(L[0]['t']);g=json.loads(json.dumps(f));g['topic']='other';assert len(F.worn(g))>=3
x=X[0];A=[tuple(z) for z in x['dos']];src=[c['s'] for c in F.get(L[1]['t'])['facts']]
def faults(change): f=F.get(L[1]['t']);f['topic']=L[1]['t'];change(f);return F.rules(f,src,A,x)
def setsay(i,s): return lambda f:f['beats'][i].update(say=s)
assert not faults(lambda f:0),faults(lambda f:0)
for s in('He scored forty-four league goals in one season.','Then Eric Cantona called him on the phone.','Yesterday he scored again for his club.','After his knee surgery he came back stronger.','You won\'t believe what he did next.','He became a football hero in one night.'): assert faults(setsay(4,s)),s
print('fresh films: all checks passed')
