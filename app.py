"""Calculadora local de apoio à avaliação antropométrica profissional de adultos.

Protocolo Jackson e Pollock (1978), Jackson, Pollock e Ward (1980),
quadro 8 do CDC/NCHS e conversão de densidade por Siri.
Não se destina a autodiagnóstico ou avaliação de crianças/adolescentes.
"""
import json
import math
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DOBRAS = ("peitoral", "axilar", "tricipital", "subescapular",
          "abdominal", "suprailiaca", "coxa")
# idade mínima/máxima observada nos estudos originais, coeficientes de densidade
PROTOCOLOS = {
    "masculino": (18, 61, 1.112, 0.00043499, 0.00000055, 0.00028826),
    "feminino": (18, 55, 1.097, 0.00046971, 0.00000056, 0.00012828),
}


def numero(valor):
    if isinstance(valor, bool):
        raise ValueError("Informe valores numéricos válidos.")
    try:
        num = float(str(valor).replace(",", "."))
    except (ValueError, TypeError):
        raise ValueError("Informe valores numéricos válidos.") from None
    if not math.isfinite(num):
        raise ValueError("Informe valores numéricos válidos.")
    return num


def calcular(dados):
    sexo = dados.get("sexo")
    if sexo not in PROTOCOLOS:
        raise ValueError("Selecione a opção utilizada pelo protocolo.")
    minimo, maximo, a, b, c, d = PROTOCOLOS[sexo]
    idade = numero(dados.get("idade"))
    if not idade.is_integer() or not minimo <= idade <= maximo:
        raise ValueError(f"Este protocolo é limitado a adultos de {minimo} a {maximo} anos para a opção selecionada.")
    dobras = [numero(dados.get(chave)) for chave in DOBRAS]
    if any(dobra <= 0 for dobra in dobras):
        raise ValueError("Todas as sete dobras devem ser maiores que zero.")
    soma = sum(dobras)
    # Fora do trecho monotônico da regressão, não extrapolar.
    if soma >= b / (2 * c):
        raise ValueError("Soma fora do domínio de cálculo adotado. Confira o protocolo e as medidas.")
    densidade = a - b * soma + c * soma ** 2 - d * idade
    if densidade <= 0:
        raise ValueError("Não foi possível obter uma estimativa válida.")
    percentual = 495 / densidade - 450
    if not 0 <= percentual <= 100:
        raise ValueError("Não foi possível obter uma estimativa válida. Confira as medidas.")
    return {
        "soma": round(soma, 2),
        "densidade": round(densidade, 5),
        "percentual": round(percentual, 1),
        "aviso": (
            "A pesquisa original recomenda cautela adicional acima de 40 anos para a equação feminina."
            if sexo == "feminino" and idade > 40 else ""
        ),
    }


class Servidor(BaseHTTPRequestHandler):
    def enviar(self, status, tipo, conteudo):
        self.send_response(status)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(conteudo)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(conteudo)

    def json(self, status, dados):
        self.enviar(status, "application/json; charset=utf-8",
                    json.dumps(dados, ensure_ascii=False).encode("utf-8"))

    def do_GET(self):
        arquivos = {"/": ("index.html", "text/html; charset=utf-8"),
                    "/style.css": ("style.css", "text/css; charset=utf-8"),
                    "/script.js": ("script.js", "application/javascript; charset=utf-8")}
        if self.path not in arquivos:
            self.enviar(404, "text/plain; charset=utf-8", b"Not found")
            return
        nome, tipo = arquivos[self.path]
        self.enviar(200, tipo, (ROOT / nome).read_bytes())

    def do_POST(self):
        if self.path != "/calcular":
            self.json(404, {"erro": "Rota não encontrada."})
            return
        try:
            tamanho = int(self.headers.get("Content-Length", "0"))
            if not 0 < tamanho <= 4096:
                raise ValueError("Solicitação inválida.")
            dados = json.loads(self.rfile.read(tamanho))
            if not isinstance(dados, dict):
                raise ValueError("Solicitação inválida.")
            self.json(200, calcular(dados))
        except (ValueError, TypeError, OverflowError) as erro:
            self.json(400, {"erro": str(erro)})

    def log_message(self, formato, *args):
        # Não registrar dados de avaliação no console.
        pass


if __name__ == "__main__":
    servidor = ThreadingHTTPServer(("127.0.0.1", 8000), Servidor)
    print("Calculadora local: http://127.0.0.1:8000")
    print("Pressione Ctrl+C para encerrar.")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        servidor.server_close()
