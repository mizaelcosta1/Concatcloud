"""Private upload/download companion; no remote URL fetching or shell execution."""
import hmac, os, re, shutil, tempfile
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, unquote
ROOT=Path(os.environ.get('DATA_ROOT','/data')).resolve()
TOKEN=os.environ['MCP_API_KEY']
LIMIT=int(os.environ.get('MAX_UPLOAD_BYTES','524288000'))
NAME=re.compile(r'[A-Za-z0-9][A-Za-z0-9._-]{0,180}\Z')
class Handler(BaseHTTPRequestHandler):
    def reply(self, code, data=b''):
        self.send_response(code); self.send_header('Content-Length',str(len(data))); self.send_header('Cache-Control','no-store'); self.end_headers(); self.wfile.write(data)
    def auth(self):
        if not hmac.compare_digest(self.headers.get('Authorization','').encode(), ('Bearer '+TOKEN).encode()):
            self.reply(401,b'Unauthorized'); return False
        return True
    def location(self):
        parts=unquote(urlsplit(self.path).path).split('/')
        if len(parts)!=3 or parts[1] not in ('media','exports') or not NAME.fullmatch(parts[2]): return None
        base=ROOT/parts[1]; p=base/parts[2]
        if p.is_symlink() or p.resolve().parent != base.resolve(): return None
        return p
    def do_GET(self):
        if self.path=='/health': self.reply(200,b'OK'); return
        if not self.auth(): return
        p=self.location()
        if p is None or not p.is_file(): self.reply(404); return
        with p.open('rb') as f:
            self.send_response(200); self.send_header('Content-Type','application/octet-stream'); self.send_header('Content-Disposition',f'attachment; filename="{p.name}"'); self.send_header('Content-Length',str(os.fstat(f.fileno()).st_size)); self.send_header('Cache-Control','no-store'); self.end_headers(); shutil.copyfileobj(f,self.wfile)
    def do_PUT(self):
        if not self.auth(): return
        p=self.location()
        if p is None or p.parent != ROOT/'media': self.reply(400); return
        if p.exists(): self.reply(409,b'File exists'); return
        try: n=int(self.headers.get('Content-Length','-1'))
        except ValueError: n=-1
        if not 0<=n<=LIMIT: self.reply(413); return
        tmp=None
        try:
            with tempfile.NamedTemporaryFile(dir=p.parent,delete=False) as f:
                tmp=Path(f.name); remaining=n
                while remaining:
                    block=self.rfile.read(min(1024*1024,remaining))
                    if not block: raise ValueError('incomplete upload')
                    f.write(block); remaining-=len(block)
            try: os.link(tmp,p) # atomic, never overwrite
            except FileExistsError: self.reply(409); return
            self.reply(201,str(p).encode())
        except (OSError,ValueError): self.reply(400,b'Upload failed')
        finally:
            if tmp is not None: tmp.unlink(missing_ok=True)
    def log_message(self,fmt,*args): pass
if __name__=='__main__': ThreadingHTTPServer(('127.0.0.1',int(os.environ.get('MEDIA_PORT','8002'))),Handler).serve_forever()
