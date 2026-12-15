import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from repasse import ler, moeda, relatorio


class TestRepasse(unittest.TestCase):
    def test_conciliacao(self):
        html = relatorio({"01": {"projeto": "<UBS>", "pendencias": 0}},
                         {"01": {"liberado_centavos": 123456}, "1": {"liberado_centavos": 999}})
        self.assertIn("<h1>R$ 1.234,56 liberados", html)
        self.assertIn("&lt;UBS&gt;", html)
        self.assertIn("Só Transferegov", html)
        self.assertEqual(moeda(5), "R$ 0,05")

    def test_invalidos(self):
        with TemporaryDirectory() as pasta:
            arquivo = Path(pasta) / "entrada.csv"
            for dados in ["01;10\n01;20", "01;-1", ";10", "01;10;20"]:
                with self.subTest(dados=dados), self.assertRaises(ValueError):
                    arquivo.write_text("instrumento;valor\n" + dados, encoding="utf-8")
                    ler(arquivo, ["instrumento", "valor"], "valor")
