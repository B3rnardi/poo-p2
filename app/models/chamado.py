from abc import ABC, abstractmethod
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Optional

from app.models.excecoes import ConflitoError, DadoInvalidoError

if TYPE_CHECKING:
    from app.models.solicitante import Solicitante
    from app.models.tecnico import Tecnico


class Chamado(ABC):
    TIPO: str = "chamado"

    def __init__(
        self,
        titulo: str,
        descricao: str,
        solicitante: "Solicitante",
        tecnico: "Tecnico",
        data_abertura: Optional[datetime | str] = None,
        id: Optional[int] = None,
        status: str = "aberto",
        solucao: Optional[str] = None,
        data_fechamento: Optional[datetime | str] = None,
    ):
        self._id = id
        self.titulo = titulo
        self.descricao = descricao
        self.solicitante = solicitante
        self.tecnico = tecnico
        if isinstance(data_abertura, str):
            self._data_abertura = datetime.fromisoformat(data_abertura)
        else:
            self._data_abertura = data_abertura or datetime.now()

        self._status = status.lower() if status else "aberto"
        self._solucao: Optional[str] = solucao

        if isinstance(data_fechamento, str):
            self._data_fechamento: Optional[datetime] = datetime.fromisoformat(data_fechamento)
        else:
            self._data_fechamento = data_fechamento

    @property
    def id(self) -> Optional[int]:
        return self._id

    @property
    def titulo(self) -> str:
        return self._titulo

    @titulo.setter
    def titulo(self, valor: str) -> None:
        if not valor or not valor.strip():
            raise DadoInvalidoError("O título do chamado não pode ser vazio.")
        self._titulo = valor.strip()

    @property
    def descricao(self) -> str:
        return self._descricao

    @descricao.setter
    def descricao(self, valor: str) -> None:
        if not valor or not valor.strip():
            raise DadoInvalidoError("A descrição do chamado não pode ser vazia.")
        self._descricao = valor.strip()

    @property
    def solicitante(self) -> "Solicitante":
        return self._solicitante

    @solicitante.setter
    def solicitante(self, valor: "Solicitante") -> None:
        if valor is None:
            raise DadoInvalidoError("Todo chamado deve possuir um solicitante.")
        self._solicitante = valor

    @property
    def tecnico(self) -> "Tecnico":
        return self._tecnico

    @tecnico.setter
    def tecnico(self, valor: "Tecnico") -> None:
        if valor is None:
            raise DadoInvalidoError("Todo chamado deve possuir um técnico responsável.")
        self._tecnico = valor

    @property
    def data_abertura(self) -> datetime:
        return self._data_abertura

    @property
    def status(self) -> str:
        return self._status

    @property
    def solucao(self) -> Optional[str]:
        return self._solucao

    @property
    def data_fechamento(self) -> Optional[datetime]:
        return self._data_fechamento

    @abstractmethod
    def prazo_sla(self) -> int:
        pass

    def calcular_prazo_sla(self) -> datetime:
        return self._data_abertura + timedelta(hours=self.prazo_sla())

    def esta_fora_do_prazo(self, referencia: Optional[datetime] = None) -> bool:
        momento_verificacao = self._data_fechamento or referencia or datetime.now()
        return momento_verificacao > self.calcular_prazo_sla()

    def fechar(self, solucao: str) -> None:
        if self._status == "fechado":
            raise ConflitoError("O chamado já se encontra fechado.")
        if not solucao or not solucao.strip():
            raise DadoInvalidoError("Um chamado não pode ser fechado sem uma solução escrita.")

        self._solucao = solucao.strip()
        self._status = "fechado"
        self._data_fechamento = datetime.now()

    def to_dict(self) -> dict:
        return {
            "id": self._id,
            "tipo": self.TIPO,
            "titulo": self._titulo,
            "descricao": self._descricao,
            "solicitante": self._solicitante.to_dict(),
            "tecnico": self._tecnico.to_dict(),
            "status": self._status,
            "data_abertura": self._data_abertura.isoformat() if isinstance(self._data_abertura, datetime) else self._data_abertura,
            "prazo_sla": self.calcular_prazo_sla().isoformat(),
            "fora_do_prazo": self.esta_fora_do_prazo(),
            "solucao": self._solucao,
            "data_fechamento": self._data_fechamento.isoformat() if isinstance(self._data_fechamento, datetime) else self._data_fechamento,
        }