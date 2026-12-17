"""Lógica do painel de indicadores CDI e IPCA. Regras em docs/design.md."""

from .armazenamento import Armazenamento
from .consulta import consultar
from .processamento import processar_resposta

__all__ = ["Armazenamento", "consultar", "processar_resposta"]
