"""Deriva Shorts (1080x1920, 30 fps) de um vídeo longo do canal.

    python ferramentas/shorts.py videos/01-sete-quedas            -> todos os Shorts de shorts.json
    python ferramentas/shorts.py videos/01-sete-quedas 14-dias    -> só um

Lê <pasta>/shorts.json:
{
  "video": "saida/sete-quedas.mp4", "srt": "saida/legenda.srt",
  "cta": ["Vídeo completo", "no link abaixo"],
  "shorts": [{"id": "14-dias", "manchete": ["SUMIU", "EM 14 DIAS"], "trechos": [[0.6, 6.9], [340.2, 374.5]]}]
}

Layout: marca e manchete no topo, o quadro inteiro do vídeo longo no centro (sobre ele mesmo
ampliado e desfocado), legenda grande embaixo e, nos últimos segundos, a chamada para o vídeo completo.
Área segura: nada importante abaixo de y=1560 nem à direita de x=930 entre y=900 e 1700 (botões do Shorts).
Saída: <pasta>/saida/shorts/<id>.mp4
"""
import os, sys, json, re, subprocess, tempfile
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
from motor import ffmpeg as _ff

W, H, FPS = 1080, 1920, 30
CAUDA = 2.5                      # segundos de quadro parado no fim, com a chamada
FUNDO = (26, 14, 7)              # BGR de #070E1A
OURO = (255, 206, 122); BRANCO = (240, 244, 250); TURQ = (112, 220, 205); CINZA = (150, 166, 188)
F = os.path.join(RAIZ, 'fontes')
def fnt(nome, t): return ImageFont.truetype(os.path.join(F, nome), t)
AB = 'ArchivoBlack-Regular.ttf'; SEMI = 'Inter-SemiBold.otf'; MED = 'Inter-Medium.otf'

def ffmpeg(): return _ff('ffmpeg')

def ler_srt(p):
    blocos = re.split(r'\n\s*\n', open(p, encoding='utf8').read().strip())
    def seg(s):
        h, m, r = s.split(':'); s_, ms = r.split(',')
        return int(h) * 3600 + int(m) * 60 + int(s_) + int(ms) / 1000
    out = []
    for b in blocos:
        ls = b.strip().splitlines()
        if len(ls) < 3: continue
        a, b_ = ls[1].split(' --> ')
        out.append((seg(a.strip()), seg(b_.strip()), ' '.join(ls[2:])))
    return out

def quebrar(txt, fonte, larg):
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    linhas, atual = [], ''
    for p in txt.split():
        t = (atual + ' ' + p).strip()
        if d.textlength(t, font=fonte) <= larg: atual = t
        else: linhas.append(atual); atual = p
    if atual: linhas.append(atual)
    return linhas

def camada_topo(manchete):
    """Marca + manchete, RGBA, desenhada uma vez."""
    im = Image.new('RGBA', (W, 640), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = fnt(SEMI, 34); t = 'PONTO CEGO DO MAPA'
    d.text(((W - d.textlength(t, font=f)) / 2, 150), t, font=f, fill=TURQ + (255,))
    y = 205
    for i, linha in enumerate(manchete):
        tam = 112
        while d.textlength(linha, font=fnt(AB, tam)) > W - 100: tam -= 4
        ff = fnt(AB, tam)
        d.text(((W - d.textlength(linha, font=ff)) / 2, y), linha, font=ff, fill=(OURO if i else BRANCO) + (255,))
        y += int(tam * 1.12)
    return np.array(im)

def camada_legenda(txt):
    for tam in (50, 44, 40):                      # nunca cortar a frase: diminui a letra até caber em 4 linhas
        f = fnt(SEMI, tam); linhas = quebrar(txt, f, 840)
        if len(linhas) <= (3 if tam == 50 else 4): break
    passo = int(tam * 1.32)
    im = Image.new('RGBA', (W, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    alt = passo * len(linhas) + 30; y0 = 10
    d.rounded_rectangle((60, y0, 940, y0 + alt), 24, fill=(7, 14, 26, 210))
    y = y0 + 15
    for l in linhas:
        d.text((500 - d.textlength(l, font=f) / 2, y), l, font=f, fill=BRANCO + (255,)); y += passo
    return np.array(im)

def camada_cta(cta):
    im = Image.new('RGBA', (W, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((90, 20, 910, 250), 30, fill=(7, 14, 26, 235), outline=OURO + (255,), width=4)
    f1 = fnt(AB, 64); f2 = fnt(MED, 46)
    d.text((500 - d.textlength(cta[0], font=f1) / 2, 55), cta[0], font=f1, fill=OURO + (255,))
    d.text((500 - d.textlength(cta[1], font=f2) / 2, 160), cta[1], font=f2, fill=BRANCO + (255,))
    return np.array(im)

def colar(fr, rgba, x, y, a=1.0):
    h, w = rgba.shape[:2]; h = min(h, fr.shape[0] - y)
    al = rgba[:h, :, 3:4].astype(np.float32) / 255 * a
    cor = rgba[:h, :, 2::-1].astype(np.float32)
    reg = fr[y:y + h, x:x + w].astype(np.float32)
    fr[y:y + h, x:x + w] = (reg * (1 - al) + cor * al).astype(np.uint8)

def camada_credito(txt):
    f = fnt(MED, 22); im = Image.new('RGBA', (W, 34), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if txt: d.rectangle((0, 0, W, 34), fill=(7, 14, 26, 255))      # cobre o crédito original cortado
    if txt: d.text((W - 30 - d.textlength(txt, font=f), 4), txt, font=f, fill=CINZA + (255,))
    return np.array(im)

MID_Y = 470
def compor(q, topo, leg, cta_a, cta, recorte, cred):
    big = cv2.resize(q, (int(1920 * H / 1080), H), interpolation=cv2.INTER_LINEAR)
    x0 = (big.shape[1] - W) // 2; bg = big[:, x0:x0 + W]
    bg = cv2.GaussianBlur(cv2.resize(bg, (W // 8, H // 8)), (0, 0), 3)
    bg = cv2.resize(bg, (W, H), interpolation=cv2.INTER_LINEAR)
    fr = (bg.astype(np.float32) * 0.35 + np.array(FUNDO, np.float32) * 0.65).astype(np.uint8)
    x0, lw = recorte; mh = int(round(1080 * W / lw))
    mid = cv2.resize(q[:, x0:x0 + lw], (W, mh), interpolation=cv2.INTER_AREA)
    y = MID_Y; fr[y:y + mh] = mid
    cv2.line(fr, (0, y - 1), (W, y - 1), (60, 46, 30), 2); cv2.line(fr, (0, y + mh), (W, y + mh), (60, 46, 30), 2)
    colar(fr, topo, 0, 0); colar(fr, cred, 0, y + mh - 38)
    yl = y + mh + 24
    if leg is not None: colar(fr, leg, 0, yl)
    if cta_a > 0: colar(fr, cta, 0, yl - 10, cta_a)
    return fr

def fazer(pasta, cfg, s):
    video = os.path.join(pasta, cfg['video']); srt = ler_srt(os.path.join(pasta, cfg['srt']))
    trechos = s['trechos']; dur = sum(b - a for a, b in trechos) + CAUDA
    saida = os.path.join(pasta, 'saida', 'shorts'); os.makedirs(saida, exist_ok=True)
    out = os.path.join(saida, f"{s['id']}.mp4")
    tmp = tempfile.mkdtemp(prefix='short_')
    # áudio: trechos com fade curto nas emendas, cauda em silêncio com fade
    fil, n = [], len(trechos)
    for i, (a, b) in enumerate(trechos):
        fil.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.12,afade=t=out:st={b - a - 0.15:.2f}:d=0.15[a{i}]")
    fil.append(''.join(f'[a{i}]' for i in range(n)) + f'concat=n={n}:v=0:a=1,apad=whole_dur={dur:.2f},afade=t=out:st={dur - 1.2:.2f}:d=1.2[a]')
    wav = os.path.join(tmp, 'a.wav')
    subprocess.run([ffmpeg(), '-y', '-loglevel', 'error', '-i', video, '-filter_complex', ';'.join(fil), '-map', '[a]',
                    '-ar', '48000', '-ac', '2', wav], check=True)
    topo = camada_topo(s['manchete']); cta = camada_cta(s.get('cta', cfg['cta']))
    recorte = s.get('recorte', cfg.get('recorte', [0, 1920])); cred = camada_credito(cfg.get('credito', ''))
    legs = {}
    enc = subprocess.Popen([ffmpeg(), '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}',
                            '-r', str(FPS), '-i', '-', '-i', wav, '-c:v', 'libx264', '-crf', '19', '-preset', 'medium',
                            '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out],
                           stdin=subprocess.PIPE)
    t_short = 0.0; ultimo = None
    for a, b in trechos:
        nq = int(round((b - a) * FPS))
        dec = subprocess.Popen([ffmpeg(), '-loglevel', 'error', '-ss', f'{a:.3f}', '-i', video, '-frames:v', str(nq),
                                '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1920x1080', '-'], stdout=subprocess.PIPE)
        for k in range(nq):
            buf = dec.stdout.read(1920 * 1080 * 3)
            if len(buf) < 1920 * 1080 * 3: break
            q = np.frombuffer(buf, np.uint8).reshape(1080, 1920, 3)
            tl = a + k / FPS; ts = t_short + k / FPS
            txt = next((c for (i0, i1, c) in srt if i0 <= tl < i1), None)
            if txt and txt not in legs: legs[txt] = camada_legenda(txt)
            ca = min(1, max(0, (ts - (dur - CAUDA - 1.0)) / 0.4))
            fr = compor(q, topo, None if (txt is None or ca > 0.5) else legs[txt], ca, cta, recorte, cred)
            enc.stdin.write(fr.tobytes()); ultimo = q
        dec.stdout.close(); dec.wait()
        t_short += nq / FPS
    fr = compor(ultimo, topo, None, 1.0, cta, recorte, cred)
    for _ in range(int(round(CAUDA * FPS))): enc.stdin.write(fr.tobytes())
    enc.stdin.close(); enc.wait()
    print(out, f'{dur:.1f} s')
    return out

if __name__ == '__main__':
    pasta = os.path.abspath(sys.argv[1]); cfg = json.load(open(os.path.join(pasta, 'shorts.json'), encoding='utf8'))
    so = sys.argv[2] if len(sys.argv) > 2 else None
    for s in cfg['shorts']:
        if so is None or s['id'] == so: fazer(pasta, cfg, s)
