class Armazenamento:
    def __init__(self):
        self.por_chave = {}  # (série, referência) -> observação
        self.tentativas = []
        self.rejeitadas = []
        self.conflitos = []

    def buscar(self, serie, referencia):
        return self.por_chave.get((serie, referencia))

    def guardar(self, serie, observacao):
        chave = (serie, observacao["referencia"])
        # Uma observação válida nunca é sobrescrita.
        if chave in self.por_chave:
            raise ValueError(f"observação já guardada: {chave}")
        self.por_chave[chave] = {
            "referencia": observacao["referencia"],
            "valor": observacao["valor"],
            "unidade": observacao["unidade"],
        }

    def observacoes(self, serie):
        chaves = sorted(chave for chave in self.por_chave if chave[0] == serie)
        return [dict(self.por_chave[chave]) for chave in chaves]

    def ultima_observacao(self, serie):
        observacoes = self.observacoes(serie)
        return observacoes[-1] if observacoes else None

    def registrar_tentativa(self, serie, data_coleta, status, erro=None):
        self.tentativas.append(
            {"serie": serie, "data_coleta": data_coleta, "status": status, "erro": erro}
        )

    def ultima_tentativa(self, serie, data_coleta):
        do_dia = [
            tentativa
            for tentativa in self.tentativas
            if tentativa["serie"] == serie and tentativa["data_coleta"] == data_coleta
        ]
        return do_dia[-1] if do_dia else None
