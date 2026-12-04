from abc import ABC
from typing import Optional

from app.models.excecoes import DadoInvalidoError


class Pessoa(ABC):
    """Classe base abstrata para pessoas (Solicitantes e Técnicos) no sistema."""

    def __init__(self, nome: str, email: str, id: Optional[int] = None):
        self._id = id
        self.nome = nome
        self.email = email

    @property
    def id(self) -> Optional[int]:
        return self._id

    @property
    def nome(self) -> str:
        return self._nome

    @nome.setter
    def nome(self, valor: str) -> None:
        if not valor or not valor.strip():
            raise DadoInvalidoError("O nome não pode ser vazio.")
        if len(valor.strip()) < 2:
            raise DadoInvalidoError("O nome deve ter pelo menos 2 caracteres.")
        self._nome = valor.strip()

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, valor: str) -> None:
        if not valor or not valor.strip():
            raise DadoInvalidoError("O e-mail não pode ser vazio.")
        email_limpo = valor.strip().lower()
        if "@" not in email_limpo or len(email_limpo) < 5:
            raise DadoInvalidoError("E-mail inválido.")
        self._email = email_limpo

    def to_dict(self) -> dict:
        return {
            "id": self._id,
            "nome": self._nome,
            "email": self._email,
        }
