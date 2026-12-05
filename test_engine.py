import engine

def test_demo(tmp_path,monkeypatch):
 monkeypatch.setattr(engine,'DB',str(tmp_path/'test.db')); s=engine.demo(); assert len(s['memories'])==4
 assert {e['action'] for e in s['events']}=={'ADD','REPLACE','FLAG CONFLICT','COEXIST','MERGE'}
 assert engine.query('Server A Python','production','2026-02-01')['memories'][0]['value']=='3.10'
 q=engine.query('Server A Python','production','2026-06-15'); assert q['memories'][0]['value']=='3.12' and len(q['conflicts'])==1
 assert engine.query('Server A Python','testing','2026-06-15')['memories'][0]['value']=='3.11'
 assert engine.ingest(dict(entity='Server A',attribute='Python version',value='9',context='production',effective='2026-07-01',source='rumor',reliability=.1))['action']=='REJECT'

def test_parse():
 assert engine.parse('Server A migrated to Python 3.12.')['value']=='3.12'
