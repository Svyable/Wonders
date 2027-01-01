"""Native schema controls, with synthetic metadata mutations kept out of production."""
import copy,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'source'))
from validate_materials import validate_materials
data=json.loads((ROOT/'source/materials.json').read_text())
ids={s['id'] for s in json.loads((ROOT/'source/sites.json').read_text())}
validate_materials(data,ids)
src=[{'label':'Synthetic fixture source','url':'https://example.org/source'}]
claim={'material':'Synthetic stone','use':'Synthetic wall','kind':'stone','evidence':'documented','sources':src,
       'origin':{'status':'unknown','locality':None,'note':'Not established'}}
fixture={'schemaVersion':1,'coverageState':'partial','records':[{'id':sorted(ids)[0],
  'scope':'Synthetic control','context':'Not a published claim','reviewSources':src,'claims':[claim]}]}
validate_materials(fixture,ids)
def reject(name,mutate):
    x=copy.deepcopy(fixture);mutate(x)
    try:validate_materials(x,ids)
    except ValueError:return
    raise RuntimeError(name+' accepted invalid evidence')
reject('unknown site',lambda x:x['records'][0].update(id='fake-site'))
reject('duplicate site',lambda x:x['records'].append(x['records'][0]))
reject('false complete coverage',lambda x:x.update(coverageState='complete'))
reject('unknown locality',lambda x:x['records'][0]['claims'][0]['origin'].update(locality='Fabricated quarry'))
reject('unsupported documented origin',lambda x:x['records'][0]['claims'][0]['origin'].update(status='documented',locality='Fabricated origin'))
reject('missing material source',lambda x:x['records'][0]['claims'][0].update(sources=[]))
reject('unsupported transport',lambda x:x['records'][0].update(transport={'status':'documented','description':'Fabricated route'}))
reject('private/non-HTTPS source',lambda x:x['records'][0]['claims'][0].update(sources=[{'label':'bad','url':'file:///tmp/x'}]))
reject('geometry import',lambda x:x['records'][0]['claims'][0].update(quarryCoordinates=[1,2]))
reject('unclassified movement',lambda x:x['records'][0].update(transport={'status':'asserted','description':'Fabricated route','sources':src}))
reject('unknown material known origin',lambda x:x['records'][0]['claims'][0].update(evidence='unknown',origin={'status':'documented','locality':'Fabricated origin','note':'unknown','sources':src}))
print('Eleven material evidence schema falsifiers rejected; production record mapping valid.')
