from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pathlib import Path
import engine
app=FastAPI(title='MemoryMesh')
@app.get('/')
def home(): return FileResponse(Path(__file__).with_name('index.html'))
@app.get('/api/state')
def state(): return engine.snapshot()
@app.post('/api/parse')
def parse(d:dict):
 try: return engine.parse(d['text'])
 except (ValueError,KeyError) as e: raise HTTPException(400,str(e))
@app.post('/api/memory')
def memory(d:dict):
 try: return engine.ingest(d)
 except (ValueError,KeyError,TypeError) as e: raise HTTPException(400,str(e))
@app.get('/api/query')
def query(q:str,context:str='',as_of:str=''):
 try: return engine.query(q,context,as_of)
 except ValueError as e: raise HTTPException(400,str(e))
@app.post('/api/demo')
def demo(): return engine.demo()
@app.post('/api/reset')
def reset(): engine.reset(); return {'ok':True}
