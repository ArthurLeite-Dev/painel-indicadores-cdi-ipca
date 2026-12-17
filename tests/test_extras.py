"""Verificações dos extras da branch iniciativa: página, frase e JSON."""

import io
import json
import sys
import unittest
from contextlib import redirect_stdout
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "src"))

from painel.__main__ import main, processar_exemplos
from painel.frase import frase_para_cliente
from painel.pagina import gerar_pagina


class TestExtras(unittest.TestCase):
    def setUp(self):
        self.painel, self.ultimo_dia, _ = processar_exemplos()

    def test_pagina_mostra_as_duas_series(self):
        pagina = gerar_pagina(self.painel, self.ultimo_dia, datetime(2026, 6, 11, 18, 0))

        self.assertIn("0,04", pagina)
        self.assertIn("0,35", pagina)

    def test_frase_do_cdi_fala_do_atraso(self):
        frase = frase_para_cliente("cdi", self.painel["cdi"], self.ultimo_dia)

        self.assertIn("0,04%", frase)
        self.assertIn("O dado de 11/06 ainda não foi publicado", frase)

    def test_json_tem_as_duas_series(self):
        saida = io.StringIO()
        with redirect_stdout(saida):
            main(["--json"])

        resultado = json.loads(saida.getvalue())

        self.assertEqual(set(resultado), {"cdi", "ipca"})


if __name__ == "__main__":
    unittest.main()
