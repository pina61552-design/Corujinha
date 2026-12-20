#!/usr/bin/env python3
"""Publica Reels no Instagram (conta Corujinha Quiz) a partir da agenda, sem Zapier.
Usa a API do Instagram com envio direto do ficheiro (sem links publicos).
Segredo necessario: IG_TOKEN (token de longa duracao). Opcional: DRY_RUN=1."""
import glob, json, os, subprocess, sys, tempfile, time, datetime, urllib.request, urllib.parse, urllib.error

TOKEN = os.environ.get('IG_TOKEN', '').strip()
DRY = os.environ.get('DRY_RUN') == '1'
API = 'https://graph.instagram.com/v21.0'
ESTADO = 'agenda/ig_estado.json'
PADRAO_AGENDAS = os.environ.get('AGENDAS', 'agenda/agenda_ig_tt_21a27*.json')
MAX_POR_EXECUCAO = int(os.environ.get('MAX_POR_EXECUCAO', '2'))
ATRASO_MAX_H = 72
REPO_PUBLICO = 'pina61552-design/corujinha-videos'

def http(url, data=None, headers=None, method=None):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return json.loads(r.read() or b'{}')
    except urllib.error.HTTPError as e:
        raise RuntimeError(f'HTTP {e.code}: {e.read().decode()[:400]}')

def legenda(v):
    p = v.get('publicacao', {})
    if isinstance(p, str):
        try: p = json.loads(p.replace("'", '"'))
        except Exception: p = {}
    texto = (p.get('descricao') or v.get('titulo') or '').strip()
    tags = ' '.join(p.get('hashtags', []))
    return (texto + '\n\n' + tags).strip()[:2150]

def publicar(item, estado):
    v = json.load(open(item['json'])); vid = v['video_id']
    d = tempfile.mkdtemp()
    subprocess.run(['gh', 'release', 'download', vid, '--repo', REPO_PUBLICO, '--pattern', vid + '.mp4', '--dir', d], check=True)
    ficheiro = os.path.join(d, vid + '.mp4'); tam = os.path.getsize(ficheiro)
    print(f'{vid}: {tam/1e6:.1f} MB, legenda: {legenda(v)[:60]!r}')
    if DRY: return 'dry-run'
    q = urllib.parse.urlencode({'media_type': 'REELS', 'upload_type': 'resumable', 'caption': legenda(v), 'share_to_feed': 'true', 'access_token': TOKEN})
    c = http(f'{API}/me/media?{q}', data=b'', method='POST')
    http(c['uri'], data=open(ficheiro, 'rb').read(), method='POST',
         headers={'Authorization': 'OAuth ' + TOKEN, 'offset': '0', 'file_size': str(tam)})
    for _ in range(60):
        s = http(f"{API}/{c['id']}?fields=status_code,status&access_token={TOKEN}")
        print('  estado:', s.get('status_code'))
        if s.get('status_code') == 'FINISHED': break
        if s.get('status_code') in ('ERROR', 'EXPIRED'): raise RuntimeError(str(s))
        time.sleep(10)
    r = http(f'{API}/me/media_publish?' + urllib.parse.urlencode({'creation_id': c['id'], 'access_token': TOKEN}), data=b'', method='POST')
    return r.get('id')

def renovar():
    try:
        r = http(f'https://graph.instagram.com/refresh_access_token?grant_type=ig_refresh_token&access_token={TOKEN}')
        print('token renovado, valido por', int(r.get('expires_in', 0)) // 86400, 'dias')
        if os.environ.get('GH_SECRETS_TOKEN') and r.get('access_token'):
            subprocess.run(['gh', 'secret', 'set', 'IG_TOKEN', '--repo', os.environ['GITHUB_REPOSITORY'], '--body', r['access_token']],
                           env={**os.environ, 'GH_TOKEN': os.environ['GH_SECRETS_TOKEN']}, check=False)
    except Exception as e:
        print('aviso: nao consegui renovar o token:', e)

def main():
    if not TOKEN and not DRY: sys.exit('Falta o segredo IG_TOKEN')
    estado = json.load(open(ESTADO)) if os.path.exists(ESTADO) else {}
    agora = datetime.datetime.now(datetime.timezone.utc); feitos = 0; mudou = False
    itens = []
    for f in sorted(glob.glob(PADRAO_AGENDAS)):
        itens += [i for i in json.load(open(f)) if i.get('plataforma') == 'instagram']
    for it in sorted(itens, key=lambda x: x['quando_utc']):
        chave = it['quando_utc'] + '|' + it['json']
        quando = datetime.datetime.fromisoformat(it['quando_utc'].replace('Z', '+00:00'))
        if chave in estado or quando > agora: continue
        if (agora - quando).total_seconds() > ATRASO_MAX_H * 3600: continue
        if feitos >= MAX_POR_EXECUCAO: break
        try:
            estado[chave] = {'media_id': publicar(it, estado), 'feito': agora.isoformat()}; mudou = True
        except subprocess.CalledProcessError:
            print('ainda sem video pronto para', it['json']); continue   # render ainda nao acabou: tenta na proxima
        except Exception as e:
            print('ERRO', it['json'], e); estado[chave + '|erro'] = str(e)[:300]; mudou = True; feitos += 1; continue
        feitos += 1
    if mudou and not DRY: json.dump(estado, open(ESTADO, 'w'), indent=1, ensure_ascii=False)
    if TOKEN and not DRY: renovar()

main()
