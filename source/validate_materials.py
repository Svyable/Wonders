#!/usr/bin/env python3
"""Evidence schema; coverage of reviewed records is not coverage of known quarries."""
import json
from pathlib import Path
from urllib.parse import urlparse
ROOT=Path(__file__).resolve().parent

def check(condition,message):
    if not condition:
        raise ValueError(message)

def nonempty(x):
    return isinstance(x,str) and bool(x.strip())

def keys(obj,required,optional,label):
    check(isinstance(obj,dict) and required<=set(obj)<=required|optional,label+' unsupported or missing field')

def links(items,label):
    check(isinstance(items,list) and bool(items),label+' needs source citations')
    for item in items:
        keys(item,{'label','url'},set(),label+' source')
        check(isinstance(item,dict) and nonempty(item.get('label')) and nonempty(item.get('url')),label+' bad source')
        u=urlparse(item['url'])
        check(u.scheme=='https' and bool(u.netloc) and not u.username and not u.password,label+' source must be a public HTTPS URL')

def validate_materials(data,site_ids):
    keys(data,{'schemaVersion','coverageState','records'},set(),'materials dataset')
    check(data.get('schemaVersion')==1,'unknown materials schema')
    check(data.get('coverageState') in ('partial','complete'),'coverageState must be explicit')
    rows=data.get('records')
    check(isinstance(rows,list),'records list missing')
    ids=set()
    for r in rows:
        keys(r,{'id','scope','context','reviewSources','claims'},{'transport'},'site record')
        ident=r.get('id')
        check(ident in site_ids and ident not in ids,'unknown or duplicate site ID')
        ids.add(ident)
        check(nonempty(r.get('scope')) and nonempty(r.get('context')),ident+' missing scope/context')
        check(isinstance(r.get('claims'),list),ident+' missing claims list')
        links(r.get('reviewSources'),ident+' reviewed references')
        if 'transport' in r:
            t=r['transport']
            keys(t,{'status','description','sources'},set(),ident+' movement context')
            check(t['status'] in ('documented','proposed','modern-relocation','in-situ','natural-process'),ident+' invalid movement status')
            check(nonempty(t['description']),ident+' missing movement qualification')
            links(t['sources'],ident+' movement sources')
        material_keys=set()
        for c in r['claims']:
            label=ident+' material claim'
            keys(c,{'material','use','kind','evidence','sources','origin'},set(),label)
            check(c['kind'] in ('stone','non-stone','natural-in-situ','mixed','unclassified'),label+' invalid material kind')
            check(nonempty(c.get('material')) and nonempty(c.get('use')),label+' missing material/use')
            key=(c['material'].strip().casefold(),c['use'].strip().casefold())
            check(key not in material_keys,label+' duplicate claim')
            material_keys.add(key)
            check(c.get('evidence') in ('documented','interpretive','unknown'),label+' evidence missing')
            links(c.get('sources'),label)
            o=c.get('origin')
            keys(o,{'status','locality','note'},{'sources'},label+' origin')
            check(isinstance(o,dict) and nonempty(o.get('note')),label+' origin limits missing')
            check(o.get('status') in ('documented','likely','unknown','not-applicable'),label+' invalid origin status')
            if o['status'] in ('documented','likely'):
                check(nonempty(o.get('locality')),label+' supported locality missing')
                links(o.get('sources'),label+' origin')
            else:
                check(o.get('locality') is None,label+' unknown/not-applicable origin cannot assert a locality')
                if o.get('sources'):links(o['sources'],label+' unknown origin context')
            if c['evidence']=='unknown':
                check(o['status'] in ('unknown','not-applicable'),label+' unknown material cannot assert source or transport')
    check((ids==site_ids)==(data['coverageState']=='complete'),'coverage flag disagrees with site IDs')
    return len(ids),sum(len(r['claims']) for r in rows)

if __name__=='__main__':
    data=json.loads((ROOT/'materials.json').read_text())
    sites=json.loads((ROOT/'sites.json').read_text())
    reviewed,claims=validate_materials(data,{s['id'] for s in sites})
    print(f'Materials evidence: {reviewed}/{len(sites)} reviewed site records, {claims} sourced claims; {data["coverageState"]}. Known provenance is separately labelled.')
