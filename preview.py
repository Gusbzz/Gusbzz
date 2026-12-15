"""Preview ao vivo do README.

Rode uma vez:  py preview.py
Depois é só editar e salvar o gerar_svgs.py: os SVGs são gerados de novo
e a página http://localhost:8000 se atualiza sozinha.
Para parar: Ctrl+C no terminal.
"""
import http.server
import os
import subprocess
import sys
import threading
import time
import re
import webbrowser

PASTA = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(PASTA, "gerar_svgs.py")
PORTA = 8000

estado = {"versao": 0, "erro": "", "aviso": "", "imagens": []}
README = os.path.join(PASTA, "README.md")


def ler_readme():
    """Lista as imagens do README.md na ordem: {src, height, href}."""
    if not os.path.exists(README):
        return []
    txt = open(README, encoding="utf-8").read()
    imgs = []
    for m in re.finditer(r'(?:<a\s[^>]*href="([^"]*)"[^>]*>\s*)?<img\s[^>]*src="([^"]+)"[^>]*>', txt):
        tag = m.group(0)
        h = re.search(r'height="(\d+)"', tag)
        imgs.append({"src": m.group(2), "height": int(h.group(1)) if h else None, "href": m.group(1)})
    return imgs


def gerar():
    # força o script filho a escrever em UTF-8 (no Windows o padrão é cp1252 e quebra os acentos)
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
    r = subprocess.run([sys.executable, SCRIPT], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", env=env)
    saida, erros = r.stdout or "", r.stderr or ""
    estado["erro"] = erros.strip() if r.returncode else ""
    estado["aviso"] = "\n".join(l for l in saida.splitlines() if l.startswith("AVISO"))
    estado["imagens"] = ler_readme()
    if estado["aviso"]:
        print(estado["aviso"])
    estado["versao"] += 1
    hora = time.strftime("%H:%M:%S")
    print(f"[{hora}] " + ("ERRO no gerar_svgs.py (veja a página)" if estado["erro"] else "SVGs atualizados"))


def marca():
    """Muda quando o script, o README.md ou alguma imagem em assets/images muda."""
    m = [os.path.getmtime(SCRIPT), os.path.getmtime(README) if os.path.exists(README) else 0]
    imgs = os.path.join(PASTA, "assets", "images")
    if os.path.isdir(imgs):
        for f in sorted(os.listdir(imgs)):
            m.append((f, os.path.getmtime(os.path.join(imgs, f))))
    return m


def vigiar():
    ultimo = None
    while True:
        try:
            m = marca()
            if m != ultimo:
                ultimo = m
                gerar()
        except FileNotFoundError:
            pass
        except Exception as e:  # nunca deixa a vigilância morrer
            estado["erro"] = f"preview.py: {type(e).__name__}: {e}"
            estado["versao"] += 1
            print("ERRO no preview:", e)
        time.sleep(0.4)


PAGINA = """<!doctype html><html><head><meta charset="utf-8"><title>Preview README</title>
<style>
 body{background:#0d1117;margin:0;padding:32px;font-family:Segoe UI,Arial,sans-serif}
 .wrap{max-width:840px;margin:0 auto;display:flex;flex-direction:column;align-items:center;gap:16px}
 .wrap>img{width:100%}
 .btns{display:flex;gap:8px}
 #erro{display:none;background:#3b1219;color:#ffb4b4;border:1px solid #e5484d;
       padding:12px 16px;border-radius:8px;white-space:pre-wrap;font:12px Consolas,monospace;width:100%;box-sizing:border-box}
 #aviso{display:none;background:#2e2410;color:#f5d38a;border:1px solid #c9952b;
       padding:10px 14px;border-radius:8px;white-space:pre-wrap;font:12px Consolas,monospace;width:100%;box-sizing:border-box}
 #st{color:#6e7681;font-size:12px}
</style></head><body><div class="wrap">
 <div id="erro"></div><div id="aviso"></div>
 <div id="conteudo" class="wrap" style="padding:0;width:100%"></div>
 <div id="st"></div>
</div><script>
let v=-1;
async function tick(){
  try{
    const r=await (await fetch('/estado',{cache:'no-store'})).json();
    if(r.versao!==v){
      v=r.versao;
      const c=document.getElementById('conteudo'); c.innerHTML='';
      let linha=null;
      for(const im of r.imagens){
        const el=document.createElement('img'); el.src=im.src+'?v='+v; el.title=im.href||'';
        if(im.height){ el.height=im.height;
          if(!linha){ linha=document.createElement('div'); linha.className='btns'; c.appendChild(linha); }
          if(im.href){ const a=document.createElement('a'); a.href=im.href; a.target='_blank'; a.appendChild(el); linha.appendChild(a);} else linha.appendChild(el);
        } else { linha=null; c.appendChild(el); }
      }
      const e=document.getElementById('erro');
      e.style.display=r.erro?'block':'none'; e.textContent=r.erro;
      const a=document.getElementById('aviso');
      a.style.display=r.aviso?'block':'none'; a.textContent=r.aviso;
      document.getElementById('st').textContent='atualizado às '+new Date().toLocaleTimeString();
    }
  }catch(_){document.getElementById('st').textContent='preview.py parado';}
  setTimeout(tick,500);
}
tick();
</script></body></html>"""


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=PASTA, **k)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self._responder(PAGINA, "text/html; charset=utf-8")
        elif self.path.startswith("/estado"):
            import json
            self._responder(json.dumps(estado), "application/json")
        else:
            super().do_GET()

    def _responder(self, texto, tipo):
        dados = texto.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(dados)))
        self.end_headers()
        self.wfile.write(dados)

    def log_message(self, *a):
        pass  # silencia o log de cada requisição


if __name__ == "__main__":
    threading.Thread(target=vigiar, daemon=True).start()
    url = f"http://localhost:{PORTA}"
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORTA), Handler)
    print(f"Preview em {url}  (Ctrl+C para parar)")
    webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nPreview encerrado.")