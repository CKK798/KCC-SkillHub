import os, json, re, pathlib, http.server, urllib.parse, webbrowser, threading, datetime, subprocess, textwrap, secrets, time, sys, shutil
from html import escape
HOME=pathlib.Path.home()
ROOTS=[HOME/'.codex'/'skills',HOME/'.agents'/'skills']
sessions={}
sessions_lock=threading.Lock()
def metadata(text):
 # Read only the front matter; this is a limited parser, not YAML validation.
 lines=text.splitlines()
 if not lines or lines[0].strip() != '---': return None, None
 try: end=next(i for i in range(1,len(lines)) if lines[i].strip() == '---')
 except StopIteration: return None, None
 fields={}; i=1
 while i<end:
  match=re.match(r'^([\w-]+):\s*(.*)$',lines[i])
  if not match: i+=1; continue
  key,value=match.groups(); i+=1
  if value in ('|','>','|-','>-','|+','>+'):
   folded=value.startswith('>'); block=[]
   while i<end and (not lines[i].strip() or lines[i][0].isspace()): block.append(lines[i]); i+=1
   value=textwrap.dedent('\n'.join(block)).strip()
   if folded: value=' '.join(value.splitlines())
  else: value=value.strip().strip('"\'')
  fields[key]=value
 return fields.get('name'),fields.get('description')

def scan(roots):
 found=[]; errors=[]; root_stats=[]
 for root in roots:
  p=pathlib.Path(root).expanduser()
  start=len(found); error_start=len(errors)
  if not p.is_dir():
   errors.append(f'目录不存在或无法访问：{p}')
   root_stats.append({'path':str(p),'count':0,'status':'不可用'})
   continue
  def onerror(err): errors.append(f'扫描失败：{err}')
  for folder, dirs, files in os.walk(p, onerror=onerror, followlinks=False):
   dirs[:]=[d for d in dirs if not (pathlib.Path(folder)/d).is_symlink()]
   for filename in files:
    if filename.lower()!='skill.md': continue
    f=pathlib.Path(folder)/filename
    try:
     s=f.read_text(encoding='utf-8-sig'); name,desc=metadata(s)
     found.append({'name':name or f.parent.name,'description':desc or '未标注用途','path':str(f),'root':str(p),'modified':datetime.datetime.fromtimestamp(f.stat().st_mtime).strftime('%Y-%m-%d %H:%M'),'basic_ok':bool(name and desc),'warning':'包含 Git LFS 指针' if s.startswith('version https://git-lfs.github.com/spec/') else ''})
    except (OSError,UnicodeError) as e: errors.append(f'无法读取 {f}：{e}')
  root_stats.append({'path':str(p),'count':len(found)-start,'status':'部分失败' if len(errors)>error_start else '完成'})
 items=list({i['path'].lower():i for i in found}.values()); token=secrets.token_urlsafe(32)
 with sessions_lock:
  now=time.monotonic()
  for key in list(sessions):
   if now-sessions[key][0]>3600: del sessions[key]
  sessions[token]=(now,{i['path'] for i in items})
 return {'skills':items,'errors':errors,'scan_token':token,'roots':root_stats}

def indexed_path(query):
 token=query.get('token',[''])[0]; path=query.get('path',[''])[0]
 with sessions_lock:
  session=sessions.get(token)
  if not session or time.monotonic()-session[0]>3600 or path not in session[1]: return None
 f=pathlib.Path(path)
 if f.name.lower()!='skill.md' or f.is_symlink() or not f.is_file(): return None
 return path
class Handler(http.server.BaseHTTPRequestHandler):
 def do_GET(self):
  if self.path=='/api/environment':
   result={'python':sys.version.split()[0], 'git_available':bool(shutil.which('git')), 'roots':[{'path':str(p),'exists':p.is_dir()} for p in ROOTS]}
   data=json.dumps(result,ensure_ascii=False).encode(); self.send_response(200); self.send_header('Content-Type','application/json; charset=utf-8'); self.end_headers(); self.wfile.write(data); return
  if self.path=='/api/skills':
   data=json.dumps(scan(ROOTS),ensure_ascii=False).encode(); self.send_response(200); self.send_header('Content-Type','application/json; charset=utf-8'); self.end_headers(); self.wfile.write(data); return
  if self.path.startswith('/api/check?'):
   path=indexed_path(urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query))
   if not path: self.send_error(404); return
   f=pathlib.Path(path); result={'missing':[], 'lfs':[], 'scripts':[], 'errors':[]}
   try:
    body=f.read_text(encoding='utf-8-sig'); root=f.parent
    for ref in re.findall(r'\]\(([^)]+)\)',body):
     ref=urllib.parse.unquote(ref.split('#')[0].strip().split(' ')[0])
     if ref and not urllib.parse.urlsplit(ref).scheme and not ref.startswith(('/', '#', '$', '{')):
      target=(root/ref).resolve()
      if not target.exists(): result['missing'].append(ref)
    for child in root.rglob('*'):
     if child.is_file() and not child.is_symlink():
      try:
       with child.open('rb') as stream: prefix=stream.read(128)
       rel=str(child.relative_to(root))
       if prefix.startswith(b'version https://git-lfs.github.com/spec/v1'): result['lfs'].append(rel)
       if child.suffix.lower() in ('.py','.ps1','.sh','.bat','.cmd','.exe'): result['scripts'].append(rel)
      except OSError: result['errors'].append(str(child))
   except (OSError,UnicodeError) as e: result['errors'].append(str(e))
   data=json.dumps(result,ensure_ascii=False).encode(); self.send_response(200); self.send_header('Content-Type','application/json; charset=utf-8'); self.end_headers(); self.wfile.write(data); return
  if self.path.startswith('/api/origin?'):
   path=indexed_path(urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query))
   if not path: self.send_error(404); return
   result={'remote':None,'commit':None,'url':None,'error':None}
   try:
    for key,args in [('remote',['remote','get-url','origin']),('commit',['rev-parse','HEAD'])]:
     proc=subprocess.run(['git','-C',str(pathlib.Path(path).parent),*args],capture_output=True,text=True,timeout=5,encoding='utf-8',errors='replace',creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
     if proc.returncode==0: result[key]=proc.stdout.strip()
   except (OSError,subprocess.TimeoutExpired): result['error']='无法读取 Git 信息'
   remote=result['remote'] or ''
   match=re.fullmatch(r'git@([A-Za-z0-9.-]+):([^\s]+)',remote)
   if match: remote='https://'+match.group(1)+'/'+match.group(2)
   parsed=urllib.parse.urlsplit(remote)
   if parsed.scheme in ('https','http') and parsed.hostname and not parsed.username and not parsed.password:
    result['url']=urllib.parse.urlunsplit((parsed.scheme,parsed.netloc,parsed.path.removesuffix('.git').rstrip('/'),'',''))
   data=json.dumps(result,ensure_ascii=False).encode(); self.send_response(200); self.send_header('Content-Type','application/json; charset=utf-8'); self.end_headers(); self.wfile.write(data); return
  if self.path=='/':
   data=pathlib.Path(__file__).with_name('index.html').read_bytes(); self.send_response(200); self.send_header('Content-Type','text/html; charset=utf-8'); self.end_headers(); self.wfile.write(data); return
  self.send_error(404)
 def do_POST(self):
  if self.path!='/api/scan' or self.headers.get('Origin') not in ('http://127.0.0.1:8765','http://localhost:8765'): self.send_error(403); return
  try:
   v=json.loads(self.rfile.read(int(self.headers.get('Content-Length','0')))); paths=v.get('paths',[])
   data=json.dumps(scan([*ROOTS,*paths]),ensure_ascii=False).encode(); self.send_response(200); self.send_header('Content-Type','application/json; charset=utf-8'); self.end_headers(); self.wfile.write(data)
  except Exception: self.send_error(400)
if __name__=='__main__':
 print('KCC SkillHub: http://127.0.0.1:8765',flush=True)
 http.server.ThreadingHTTPServer(('127.0.0.1',8765),Handler).serve_forever()
