#!/usr/bin/env python3
"""Validate geospatial, provenance, chronology and authored schematic invariants."""
import json,math,re
from pathlib import Path
from urllib.parse import urlparse
ROOT=Path(__file__).resolve().parent
read=lambda name:json.loads((ROOT/(name+'.json')).read_text())
sites,events,portals=read('sites'),read('chronology'),read('portals')
def https(url):return isinstance(url,str) and urlparse(url).scheme=='https' and bool(urlparse(url).netloc)
def sources(items):return isinstance(items,list) and bool(items) and all(x.get('label') and https(x.get('url')) for x in items)
ids=set()
for s in sites:
    assert re.fullmatch(r'[a-z0-9_-]+',s['id']) and s['id'] not in ids, f'duplicate/invalid site {s["id"]}'
    ids.add(s['id'])
    assert all(s.get(k) for k in ('id','name','place','country','region','date','era','desc','source'))
    assert -90<=s['lat']<=90 and -180<=s['lon']<=180
    assert -12000<=s['start']<=2026
    assert s['region'] in ('Africa','Asia','Europe','North America','South America','Oceania')
    assert s['status'] in ('preview','immersive') and https(s['source'])
    if 'evidence' in s:
        e=s['evidence']
        assert e['classification'] in ('heritage-reference','documentary-archaeology','published-survey')
        assert e['geometry']=='schematic-no-survey-import'
        assert e['observationClass'] in ('documented','detected','interpretive','disputed','unknown') and e['interpretationClass']=='interpretive'
        assert all(e.get(k) for k in ('note','method','interpretation','historicalAge','rights','coordinateScope')) and sources(e['sources'])
        if 'coordinateDMS' in e:
            for axis in ('lat','lon'):
                degree,minute,second=e['coordinateDMS'][axis]
                assert 0<=minute<60 and 0<=second<=60
                dec=math.copysign(abs(degree)+minute/60+second/3600,degree)
                assert abs(dec-s[axis])<1e-5,(s['id'],axis,dec,s[axis])
for e in events:
    assert e['site_id'] in ids,e['site_id']
    assert isinstance(e['year'],(int,float)) and -12000<=e['year']<=2026
    assert e.get('title') and e.get('description')
    if e.get('entry_type')=='portal-phase':
        assert e['clock'] in ('history','research','heritage') and sources(e['sources'])
assert sum(s['status']=='immersive' for s in sites)==2
print('Validated',len(sites),'unique locations and',len(events),'source-linked historical entries.')
assert len({p['id'] for p in portals})==len(portals)
assert {p['id'] for p in portals}=={s['id'] for s in sites if s['status']!='immersive'}
shapes={'box':7,'cylinder':6,'cone':7,'pyramid':5,'ring':7,'path':3,'water':4,'tree':3,'stairs':5,'walls':6,'roof':5,'wheel':5,'arch':6}
colors={'sky','mist','ground','stone','light','dark','accent','green'}
def numbers(xs):
    return all(numbers(x) if isinstance(x,list) else isinstance(x,(int,float)) and math.isfinite(x) for x in xs)
scene_signatures=set()
for p in portals:
    assert len(p['stages'])==3 and https(p['source'])
    years=[x['year'] for x in p['stages']]
    assert all(isinstance(y,int) for y in years) and years==sorted(set(years)),p['id']
    assert all(x.get('story') and x.get('name') and sources(x['sources']) and x['clock'] in ('history','research','heritage') for x in p['stages'])
    assert p.get('caveat') and p['renderer']=='procedural-interpretive'
    if 'scene' in p:
        scene=p['scene'];assert scene['units']=='illustrative narrative units' and scene['note'] and p.get('evidenceTimeline')
        fs=scene['features'];assert len(fs)>=5
        for f in fs:
            assert f['name'] and f['shape'] in shapes and f['color'] in colors
            assert len(f['args'])==shapes[f['shape']] and numbers(f['args'])
            assert len(f['phases'])==3 and all(isinstance(k,(int,float)) and 0<=k<=1 for k in f['phases']) and any(f['phases'])
        sig=json.dumps([(f['shape'],f['args'],f['phases']) for f in fs],sort_keys=True)
        assert sig not in scene_signatures,p['id'];scene_signatures.add(sig)
        assert next(s for s in sites if s['id']==p['id'])['evidence']['geometry']=='schematic-no-survey-import'
print('Validated',len(portals),'evidence-labelled 4D Timeportals;',len(scene_signatures),'individually authored schematic layouts.')
release=read('atlas_release')
assert release['schemaVersion']==1
assert release['siteCount']==len(sites) and release['portalCount']==len(portals) and release['chronologyEntryCount']==len(events)
cohorts=[i for values in release['siteCohorts'].values() for i in values]
assert len(cohorts)==len(set(cohorts))==len(ids) and set(cohorts)==ids
assert release['authoredSchematicSceneCount']==len(scene_signatures)
assert release['chronologyClasses']=={'originalChapters':sum(e.get('entry_type')!='portal-phase' for e in events),'portalPhases':sum(e.get('entry_type')=='portal-phase' for e in events)}
assert release['measuredSurveyGeometryImported']==0
print('Exact atlas release manifest matches the native source.')
