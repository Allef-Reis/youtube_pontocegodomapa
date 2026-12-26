"""Narração com a voz provisória do canal (Kokoro, "Alex", português do Brasil).

  python ferramentas/voz.py videos/00-piloto-brasil-vazio/narracao.json saida.wav

Na primeira vez, baixa o modelo (cerca de 350 MB) para modelos/.
"""
import json, os, sys, tarfile, urllib.request
import numpy as np
import onnxruntime as ort
import soundfile as sf
import espeakng_loader
from scipy.signal import resample_poly
from phonemizer import phonemize
from phonemizer.backend.espeak.wrapper import EspeakWrapper

EspeakWrapper.set_library(espeakng_loader.get_library_path())
EspeakWrapper.set_data_path(espeakng_loader.get_data_path())

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
MODELOS = os.path.join(RAIZ, "modelos")
NOME = "kokoro-multi-lang-v1_0"
URL = f"https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/{NOME}.tar.bz2"
SR = 48000


def carregar():
    pasta = os.path.join(MODELOS, NOME)
    if not os.path.exists(os.path.join(pasta, "voices.bin")):
        os.makedirs(MODELOS, exist_ok=True)
        pacote = pasta + ".tar.bz2"
        print("baixando o modelo de voz...")
        urllib.request.urlretrieve(URL, pacote)
        with tarfile.open(pacote) as t:
            t.extractall(MODELOS, filter="data")
        os.remove(pacote)
    simbolos = {}
    for linha in open(os.path.join(pasta, "tokens.txt"), encoding="utf8"):
        a, b = linha.rstrip("\n").rsplit(" ", 1)
        simbolos[a or " "] = int(b)
    sessao = ort.InferenceSession(os.path.join(pasta, "model.onnx"))
    vozes = np.fromfile(os.path.join(pasta, "voices.bin"), np.float32).reshape(-1, 510, 1, 256)
    nomes = sessao.get_modelmeta().custom_metadata_map["speaker_names"].split(",")
    return sessao, simbolos, vozes, nomes


def falar(motor, texto, voz="pm_alex", velocidade=0.96):
    sessao, simbolos, vozes, nomes = motor
    fon = phonemize(texto, "pt-br", preserve_punctuation=True, with_stress=True).strip()
    ids = [simbolos[c] for c in fon if c in simbolos]
    if len(ids) >= 510:
        raise ValueError("Fala longa demais; divida em frases menores: " + texto[:60])
    som = sessao.run(None, {
        "tokens": np.array([[0, *ids, 0]], np.int64),
        "style": vozes[nomes.index(voz)][len(ids)],
        "speed": np.array([velocidade], np.float32),
    })[0].reshape(-1)
    ativo = np.where(np.abs(som) > 0.01)[0]
    som = som[max(0, ativo[0] - 720):ativo[-1] + 2880]
    som = resample_poly(som, 2, 1)  # 24 kHz -> 48 kHz
    return som * 0.1 / np.sqrt((som ** 2).mean())


def main(entrada, saida):
    r = json.load(open(entrada, encoding="utf8"))
    motor = carregar()
    trilha = np.zeros(int(r["duracao"] * SR), np.float32)
    falas = r["falas"]
    for i, f in enumerate(falas):
        som = falar(motor, f["texto"], r["voz"], r["velocidade"])
        k = int(f["inicio"] * SR)
        fim = f["inicio"] + len(som) / SR
        limite = falas[i + 1]["inicio"] if i + 1 < len(falas) else r["duracao"]
        aviso = "  <-- INVADE A PRÓXIMA FALA" if fim > limite else ""
        print(f"{f['inicio']:6.1f} a {fim:6.1f}s  {f['texto'][:50]}{aviso}")
        som = som[:len(trilha) - k]
        trilha[k:k + len(som)] += som
    sf.write(saida, trilha, SR)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
