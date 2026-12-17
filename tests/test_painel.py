"""As duas verificações pedidas no PDF do case.

As regras estão em docs/design.md e as entradas em exemplos/.
"""

import json
import sys
import unittest
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
EXEMPLOS = RAIZ / "exemplos"
sys.path.insert(0, str(RAIZ / "src"))

DIA_1 = ["cdi_2026-06-10_200.json", "ipca_2026-06-10_200.json"]
DIA_2 = ["cdi_2026-06-11_503.json"]


def carregar_exemplo(nome):
    with open(EXEMPLOS / nome, encoding="utf-8") as arquivo:
        return json.load(arquivo)


class TestPainel(unittest.TestCase):
    def setUp(self):
        from painel import Armazenamento, consultar, processar_resposta

        self.armazenamento = Armazenamento()
        self.processar_resposta = processar_resposta
        self.consultar = consultar

    def processar(self, nomes):
        for nome in nomes:
            self.processar_resposta(self.armazenamento, carregar_exemplo(nome))

    def test_registro_repetido_nao_duplica_observacao(self):
        entrada_cdi = carregar_exemplo("cdi_2026-06-10_200.json")["corpo"]
        self.assertEqual(len(entrada_cdi), 2)

        self.processar(DIA_1)
        self.processar(DIA_1)

        observacoes = self.armazenamento.observacoes("cdi")

        self.assertEqual(len(observacoes), 1)
        self.assertEqual(observacoes[0]["referencia"], "2026-06-10")

    def test_falha_conserva_ultimo_cdi_com_atraso_e_ipca_segue_vigente(self):
        self.processar(DIA_1 + DIA_2)

        painel = self.consultar(self.armazenamento, date(2026, 6, 11))

        cdi = painel["cdi"]
        self.assertEqual(cdi["valor"], 0.04)
        self.assertEqual(cdi["unidade"], "%")
        self.assertEqual(cdi["referencia"], "2026-06-10")
        self.assertEqual(cdi["status"], "atrasado")

        ipca = painel["ipca"]
        self.assertEqual(ipca["valor"], 0.35)
        self.assertEqual(ipca["unidade"], "%")
        self.assertEqual(ipca["referencia"], "2026-05")
        self.assertEqual(ipca["status"], "vigente")


if __name__ == "__main__":
    unittest.main()
