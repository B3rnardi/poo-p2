from typing import Optional

from app.models.excecoes import DadoInvalidoError
from app.models.pessoa import Pessoa


class Solicitante(Pessoa):
    """Representa um solicitante de chamados de TI."""

    def __init__(self, nome: str, email: str, departamento: str, id: Optional[int] = None):
        super().__init__(nome=nome, email=email, id=id)
        self.departamento = departamento

    @property
    def departamento(self) -> str:
        return self._departamento

    @departamento.setter
    def departamento(self, valor: str) -> None:
        if not valor or not valor.strip():
            raise DadoInvalidoError("O departamento não pode ser vazio.")
        self._departamento = valor.strip()

    def to_dict(self) -> dict:
        dados = super().to_dict()
        dados["departamento"] = self._departamento
        return dados
