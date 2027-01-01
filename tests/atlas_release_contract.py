"""Negative controls for the actual native atlas source validator."""
from pathlib import Path
import json,shutil,subprocess,sys,tempfile
ROOT=Path(__file__).resolve().parents[1]/'source'
names=['sites','portals','chronology','atlas_release']
with tempfile.TemporaryDirectory() as d:
 p=Path(d)
 shutil.copy(ROOT/'validate.py',p/'validate.py')
 originals={n:json.loads((ROOT/(n+'.json')).read_text()) for n in names}
 def test(name,mutate):
  data=json.loads(json.dumps(originals));mutate(data)
  for n,x in data.items():(p/(n+'.json')).write_text(json.dumps(x))
  run=subprocess.run([sys.executable,str(p/'validate.py')],capture_output=True,text=True)
  assert run.returncode!=0,name+' accepted an invalid release'
 def duplicate_site(d):d['sites'][25]['id']=d['sites'][24]['id']
 def bad_coordinate(d):d['sites'][24]['lon']=999
 def bad_source(d):d['sites'][24]['evidence']['sources'][0]['url']='file:///wrong'
 def fake_survey(d):d['sites'][24]['evidence']['geometry']='actual-scan'
 def duplicate_scene(d):
  d['portals'][23]['scene']['features']=d['portals'][22]['scene']['features']
 def bad_clock(d):d['portals'][22]['stages'][2]['clock']='new-construction-proven'
 def bad_primitive(d):d['portals'][22]['scene']['features'][0]['shape']='unverified-tunnel'
 def fake_count(d):d['atlas_release']['measuredSurveyGeometryImported']=1
 for name,mutate in [('duplicate site',duplicate_site),('bad coordinate',bad_coordinate),('unlinked source',bad_source),('fabricated imported scan',fake_survey),('duplicated scene',duplicate_scene),('invalid clock',bad_clock),('unknown feature',bad_primitive),('false imported-survey count',fake_count)]:test(name,mutate)
print('Eight release integrity falsifiers rejected by actual validator.')
