from app.models.chamado import Chamado
from app.models.excecoes import DadoInvalidoError


class Hardware(Chamado):
    """Chamado relacionado a falhas físicas em equipamentos do campus."""

    TIPO = "hardware"
    SLA_HORAS = 24

    def __init__(self, *args, equipamento: str = "Não especificado", **kwargs):
        super().__init__(*args, **kwargs)
        self.equipamento = equipamento

    @property
    def equipamento(self) -> str:
        return self._equipamento

    @equipamento.setter
    def equipamento(self, valor: str) -> None:
        if not valor or not valor.strip():
            raise DadoInvalidoError("O equipamento do chamado de hardware deve ser informado.")
        self._equipamento = valor.strip()

    def prazo_sla(self) -> int:
        return self.SLA_HORAS

    def to_dict(self) -> dict:
        dados = super().to_dict()
        dados["tipo"] = self.TIPO
        dados["equipamento"] = self.equipamento
        dados["prazo_sla_horas"] = self.prazo_sla()
        return dados


class Software(Chamado):
    """Chamado relacionado a instalação, erro ou licença de programas."""

    TIPO = "software"
    SLA_HORAS = 12

    def __init__(self, *args, sistema: str = "Não especificado", **kwargs):
        super().__init__(*args, **kwargs)
        self.sistema = sistema

    @property
    def sistema(self) -> str:
        return self._sistema

    @sistema.setter
    def sistema(self, valor: str) -> None:
        if not valor or not valor.strip():
            raise DadoInvalidoError("O nome do sistema/software deve ser informado.")
        self._sistema = valor.strip()

    def prazo_sla(self) -> int:
        return self.SLA_HORAS

    def to_dict(self) -> dict:
        dados = super().to_dict()
        dados["tipo"] = self.TIPO
        dados["sistema"] = self.sistema
        dados["prazo_sla_horas"] = self.prazo_sla()
        return dados


class Rede(Chamado):
    """Chamado relacionado a conectividade, Wi-Fi, cabeamento ou servidores."""

    TIPO = "rede"
    SLA_HORAS = 4

    def __init__(self, *args, localizacao: str = "Não especificada", **kwargs):
        super().__init__(*args, **kwargs)
        self.localizacao = localizacao

    @property
    def localizacao(self) -> str:
        return self._localizacao

    @localizacao.setter
    def localizacao(self, valor: str) -> None:
        if not valor or not valor.strip():
            raise DadoInvalidoError("A localização do problema de rede deve ser informada.")
        self._localizacao = valor.strip()

    def prazo_sla(self) -> int:
        return self.SLA_HORAS

    def to_dict(self) -> dict:
        dados = super().to_dict()
        dados["tipo"] = self.TIPO
        dados["localizacao"] = self.localizacao
        dados["prazo_sla_horas"] = self.prazo_sla()
        return dados