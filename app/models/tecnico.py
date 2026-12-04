from typing import Optional

from app.models.excecoes import DadoInvalidoError
from app.models.pessoa import Pessoa


class Tecnico(Pessoa):
    """Representa um técnico de TI responsável pelo atendimento de chamados."""

    def __init__(self, nome: str, email: str, especialidade: str, id: Optional[int] = None):
        super().__init__(nome=nome, email=email, id=id)
        self.especialidade = especialidade

    @property
    def especialidade(self) -> str:
        return self._especialidade

    @especialidade.setter
    def especialidade(self, valor: str) -> None:
        if not valor or not valor.strip():
            raise DadoInvalidoError("A especialidade não pode ser vazia.")
        self._especialidade = valor.strip()

    def to_dict(self) -> dict:
        dados = super().to_dict()
        dados["especialidade"] = self._especialidade
        return dados
