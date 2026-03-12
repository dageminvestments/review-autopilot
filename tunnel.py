"""
HTTP tunnel via ppng.io (piping server).
Queue-based design: browser notifies Python of request IDs via a queue channel.
"""
import requests, threading, os, json, base64, time, secrets, re
import urllib.request, urllib.error, urllib3
urllib3.disable_warnings()

PPNG = 'https://ppng.io'
LOCAL = 'http://127.0.0.1:8080'
proxies = {'http': os.environ['HTTPS_PROXY'], 'https': os.environ['HTTPS_PROXY']}
TUNNEL_ID = 'ra_' + secrets.token_hex(6)

# ─── Local FastAPI fetch ───────────────────────────────────────────────────────

def fetch_local(method, path, headers=None, body=None):
    if not path.startswith('/'):
        path = '/' + path
    url = LOCAL + path
    h = {k: v for k, v in (headers or {}).items()
         if k.lower() not in ('host', 'content-length', 'transfer-encoding')}
    data = None
    if body:
        data = body if isinstance(body, bytes) else body.encode('utf-8')
        h['Content-Length'] = str(len(data))
    try:
        req = urllib.request.Request(url, data=data, headers=h, method=method)
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(req, timeout=30) as resp:
            return resp.status, dict(resp.headers), resp.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()
    except Exception as e:
        print(f'fetch_local error: {e}', flush=True)
        return 502, {}, f'502: {e}'.encode()

def inline_resources(html):
    """Inline CSS stylesheets and inject relay JS."""
    def replace_css(m):
        css_path = m.group(1)
        if css_path.startswith('http'):
            return m.group(0)
        _, _, css_body = fetch_local('GET', css_path)
        if css_body:
            return f'<style>\n{css_body.decode("utf-8", errors="replace")}\n</style>'
        return m.group(0)

    # Inline CSS (both attribute orderings)
    html = re.sub(
        r'<link\b[^>]*\brel=["\']stylesheet["\'][^>]*\bhref=["\']([^"\']+)["\'][^>]*/?>\s*',
        replace_css, html)
    html = re.sub(
        r'<link\b[^>]*\bhref=["\']([^"\']+)["\'][^>]*\brel=["\']stylesheet["\'][^>]*/?>\s*',
        replace_css, html)

    # Inject relay script before </body>
    relay_script = make_relay_script()
    if '</body>' in html:
        html = html.replace('</body>', relay_script + '\n</body>', 1)
    else:
        html += relay_script

    return html


def make_relay_script():
    return f'''
<script>
(function() {{
if (window.__RELAY_LOADED__) return;
window.__RELAY_LOADED__ = true;
const T="{TUNNEL_ID}", PPNG="https://ppng.io";

async function relay(method, path, hdrs, body) {{
  const id = Math.random().toString(36).substr(2,9);
  const ic=T+"_in_"+id, oc=T+"_out_"+id, qc=T+"_queue";
  const payload = JSON.stringify({{id,method,path,headers:hdrs||{{}},
    body:body?btoa(unescape(encodeURIComponent(body))):null}});
  const [,,r] = await Promise.all([
    fetch(PPNG+"/"+qc,{{method:"POST",body:id}}),
    fetch(PPNG+"/"+ic,{{method:"POST",body:payload}}),
    fetch(PPNG+"/"+oc)
  ]);
  const txt = await r.text();
  try{{return JSON.parse(txt);}}catch(e){{return {{status:500,body:btoa(txt)}};}}
}}

async function navigate(path) {{
  document.body.innerHTML='<div style="position:fixed;top:50%;left:50%;transform:translate(-50%,-50%);text-align:center;font-family:sans-serif"><div style="border:3px solid #4f46e5;border-top-color:transparent;border-radius:50%;width:32px;height:32px;animation:spin .7s linear infinite;margin:0 auto 12px"></div><div style="color:#4f46e5">Loading...</div></div><style>@keyframes spin{{to{{transform:rotate(360deg)}}}}</style>';
  try {{
    const resp = await relay("GET",path,{{}},null);
    if(resp.status>=300&&resp.status<400){{navigate(resp.location||"/");return;}}
    const html=decodeURIComponent(escape(atob(resp.body||"")));
    document.open();document.write(html);document.close();
  }} catch(e) {{ document.body.innerHTML="Error: "+e; }}
}}

window.addEventListener("click",function(e){{
  const a=e.target.closest("a[href]");
  if(!a)return;
  const href=a.getAttribute("href");
  if(!href||href.startsWith("#")||href.startsWith("javascript")||href.startsWith("mailto")||
     href.startsWith("http"))return;
  e.preventDefault();e.stopPropagation();
  const path=href.startsWith("/")?href:"/"+href;
  navigate(path);
}},true);

window.addEventListener("submit",async function(e){{
  e.preventDefault();e.stopPropagation();
  const form=e.target;
  const method=(form.method||"GET").toUpperCase();
  const action=form.getAttribute("action")||location.pathname;
  const path=action.startsWith("http")?new URL(action).pathname:action;
  const data=new URLSearchParams(new FormData(form)).toString();
  try {{
    const resp=await relay(method,method==="POST"?path:path+(data?"?"+data:""),
      {{"content-type":"application/x-www-form-urlencoded"}},
      method==="POST"?data:null);
    if(resp.status>=300&&resp.status<400){{navigate(resp.location||"/");return;}}
    const html=decodeURIComponent(escape(atob(resp.body||"")));
    document.open();document.write(html);document.close();
  }} catch(e) {{ alert("Error: "+e); }}
}},true);

window.__relay=relay;
window.__navigate=navigate;
}})();
</script>'''


# ─── Request handler ───────────────────────────────────────────────────────────

def handle_request(req_id):
    ic = f'{TUNNEL_ID}_in_{req_id}'
    oc = f'{TUNNEL_ID}_out_{req_id}'
    try:
        r = requests.get(f'{PPNG}/{ic}', proxies=proxies, verify=True, timeout=60)
        if r.status_code != 200:
            return
        data = json.loads(r.content)
        method  = data.get('method', 'GET').upper()
        path    = data.get('path', '/')
        headers = data.get('headers', {})
        body_b64 = data.get('body')
        body = base64.b64decode(body_b64).decode('utf-8', errors='replace') if body_b64 else None

        print(f'[>] {method} {path}', flush=True)

        # Handle API vs page requests
        is_api = any(path.startswith(p) for p in [
            '/api/', '/auth/', '/customers/', '/reviews/', '/settings/',
            '/onboarding/', '/billing/', '/webhook/', '/token'
        ])

        if method == 'GET' and not is_api:
            status, resp_headers, resp_body = fetch_local('GET', path, headers)
            ct = resp_headers.get('content-type', resp_headers.get('Content-Type', ''))
            if 'html' in ct and resp_body:
                html = inline_resources(resp_body.decode('utf-8', errors='replace'))
                resp_body = html.encode('utf-8')
        else:
            status, resp_headers, resp_body = fetch_local(method, path, headers,
                                                           body.encode() if body else None)

        ct = resp_headers.get('content-type', resp_headers.get('Content-Type', 'text/html'))
        location = resp_headers.get('location', resp_headers.get('Location', ''))
        print(f'[<] {status} ({len(resp_body or b"")}b)', flush=True)

        resp_data = {
            'status': status,
            'ct': ct,
            'body': base64.b64encode(resp_body or b'').decode(),
            'location': location,
        }
        requests.post(f'{PPNG}/{oc}', data=json.dumps(resp_data),
                      proxies=proxies, verify=True, timeout=30)
    except Exception as e:
        print(f'[!] handler error ({req_id}): {e}', flush=True)
        try:
            err_body = f'<h1>Error</h1><p>{e}</p>'.encode()
            err = {'status': 500, 'ct': 'text/html',
                   'body': base64.b64encode(err_body + make_relay_script().encode()).decode()}
            requests.post(f'{PPNG}/{oc}', data=json.dumps(err),
                         proxies=proxies, verify=True, timeout=10)
        except:
            pass


# ─── Queue listener ────────────────────────────────────────────────────────────

def queue_listener():
    """Listen for incoming request IDs via the queue channel."""
    qc = f'{TUNNEL_ID}_queue'
    print('[*] Queue listener started', flush=True)
    while True:
        try:
            r = requests.get(f'{PPNG}/{qc}', proxies=proxies, verify=True, timeout=300)
            if r.status_code == 200:
                req_id = r.text.strip()
                if req_id:
                    t = threading.Thread(target=handle_request, args=(req_id,), daemon=True)
                    t.start()
        except Exception as e:
            print(f'[!] Queue error: {e}', flush=True)
            time.sleep(1)


# ─── Entry page server ─────────────────────────────────────────────────────────

def make_entry_html():
    return f'''<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Review Autopilot</title>
<style>
*{{box-sizing:border-box}}
body{{margin:0;background:#f5f5ff;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;
  display:flex;flex-direction:column;justify-content:center;align-items:center;height:100vh;gap:16px}}
.dot{{width:48px;height:48px;border:4px solid #e0e7ff;border-top-color:#4f46e5;
  border-radius:50%;animation:spin .8s linear infinite}}
@keyframes spin{{to{{transform:rotate(360deg)}}}}
p{{color:#6366f1;font-size:15px;margin:0}}
</style>
</head>
<body>
<div class="dot"></div>
<p>Starting Review Autopilot...</p>
{make_relay_script()}
<script>
// Load the actual app
window.__navigate("/");
</script>
</body>
</html>'''


def page_server():
    """Continuously serve the entry HTML."""
    url = f'{PPNG}/{TUNNEL_ID}_page'
    while True:
        try:
            html = make_entry_html().encode('utf-8')
            requests.put(url, data=html, proxies=proxies, verify=True, timeout=120)
            print('[*] Entry page delivered, ready for next visitor', flush=True)
        except Exception as e:
            print(f'[!] Page server error: {e}', flush=True)
            time.sleep(2)


# ─── Main ──────────────────────────────────────────────────────────────────────

def main():
    PAGE_URL = f'{PPNG}/{TUNNEL_ID}_page'

    print(f'\n{"═"*56}')
    print(f'  Review Autopilot — Live Preview')
    print(f'{"═"*56}')
    print(f'\n  Open this URL in your browser:\n')
    print(f'  {PAGE_URL}')
    print(f'\n{"═"*56}\n', flush=True)

    threading.Thread(target=page_server, daemon=True).start()
    threading.Thread(target=queue_listener, daemon=True).start()

    # Keep main thread alive
    try:
        while True:
            time.sleep(60)
    except KeyboardInterrupt:
        print('\n[*] Tunnel stopped.', flush=True)


if __name__ == '__main__':
    main()
