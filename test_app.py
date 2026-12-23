import json
import threading
import unittest
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from http.server import ThreadingHTTPServer
from app import calcular, Servidor, DOBRAS


def dados_teste(sexo="masculino", idade=35):
    return {"sexo": sexo, "idade": idade, **dict.fromkeys(DOBRAS, "12.5")}


class TestCalculo(unittest.TestCase):
    def test_equacao_masculina(self):
        res = calcular(dados_teste())
        self.assertEqual(res["soma"], 87.5)
        self.assertAlmostEqual(res["densidade"], 1.06806, places=5)
        self.assertEqual(res["percentual"], 13.5)

    def test_equacao_feminina(self):
        res = calcular(dados_teste("feminino", 35))
        self.assertEqual(res["soma"], 87.5)
        self.assertAlmostEqual(res["densidade"], 1.0557, places=4)
        self.assertEqual(res["percentual"], 18.9)

    def test_idade_invalida(self):
        for sexo, idade in [("masculino", 17), ("feminino", 56), ("masculino", 62)]:
            with self.subTest(sexo=sexo, idade=idade), self.assertRaises(ValueError):
                calcular(dados_teste(sexo, idade))

    def test_campo_invalido(self):
        for valor in ["", "-1", "NaN", "Infinity", "0", "99999"]:
            d = dados_teste()
            d["coxa"] = valor
            with self.subTest(valor=valor), self.assertRaises(ValueError):
                calcular(d)

    def test_aviso(self):
        self.assertTrue(calcular(dados_teste("feminino", 41))["aviso"])
        self.assertFalse(calcular(dados_teste("feminino", 40))["aviso"])


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), Servidor)
        cls.url = f"http://127.0.0.1:{cls.srv.server_port}"
        cls.thread = threading.Thread(target=cls.srv.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()
        cls.thread.join()

    def test_arquivos(self):
        for rota in ["/", "/style.css", "/script.js"]:
            with urlopen(self.url + rota) as res:
                self.assertEqual(res.status, 200)
                self.assertTrue(res.read())

    def test_api(self):
        req = Request(self.url + "/calcular", json.dumps(dados_teste()).encode(),
                      {"Content-Type": "application/json"})
        with urlopen(req) as res:
            self.assertEqual(json.load(res), calcular(dados_teste()))

    def test_api_rejeita_menores(self):
        req = Request(self.url + "/calcular", json.dumps(dados_teste(idade=17)).encode(),
                      {"Content-Type": "application/json"})
        with self.assertRaises(HTTPError) as erro:
            urlopen(req)
        self.assertEqual(erro.exception.code, 400)


if __name__ == "__main__":
    unittest.main()
