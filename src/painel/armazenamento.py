"""Armazenamento em memória. Nunca apaga nem sobrescreve uma observação válida."""


class Armazenamento:
    def __init__(self):
        self._observacoes = {}  # chave: (série, referência)
        self.tentativas = []
        self.rejeitadas = []
        self.conflitos = []

    def buscar(self, serie, referencia):
        return self._observacoes.get((serie, referencia))

    def inserir(self, serie, observacao):
        chave = (serie, observacao["referencia"])
        if chave in self._observacoes:
            raise ValueError(f"observação já guardada: {chave}")
        self._observacoes[chave] = {
            "referencia": observacao["referencia"],
            "valor": observacao["valor"],
            "unidade": observacao["unidade"],
        }

    def observacoes(self, serie):
        """Observações da série, da referência mais antiga para a mais nova."""
        return [
            dict(observacao)
            for (serie_guardada, _), observacao in sorted(self._observacoes.items())
            if serie_guardada == serie
        ]

    def ultima_observacao(self, serie):
        observacoes = self.observacoes(serie)
        return observacoes[-1] if observacoes else None

    def registrar_tentativa(self, serie, data_coleta, status, erro=None):
        self.tentativas.append(
            {"serie": serie, "data_coleta": data_coleta, "status": status, "erro": erro}
        )

    def tentativas_do_dia(self, serie, data_coleta):
        return [
            tentativa
            for tentativa in self.tentativas
            if tentativa["serie"] == serie and tentativa["data_coleta"] == data_coleta
        ]

    def conflitos_da_serie(self, serie):
        return [conflito for conflito in self.conflitos if conflito["serie"] == serie]
