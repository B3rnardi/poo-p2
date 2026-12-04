from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel, ConfigDict, Field

TipoChamadoLiteral = Literal["hardware", "software", "rede"]
StatusChamadoLiteral = Literal["ABERTO", "FECHADO"]


class PessoaBase(BaseModel):
    nome: str = Field(..., min_length=2, max_length=100, description="Nome completo")
    email: str = Field(..., min_length=5, max_length=120, description="E-mail de contato")


class SolicitanteCreate(PessoaBase):
    departamento: str = Field(..., min_length=2, max_length=80, description="Setor ou departamento")


class SolicitanteUpdate(BaseModel):
    nome: Optional[str] = Field(None, min_length=2, max_length=100)
    email: Optional[str] = Field(None, min_length=5, max_length=120)
    departamento: Optional[str] = Field(None, min_length=2, max_length=80)


class SolicitanteResponse(SolicitanteCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)


class TecnicoCreate(PessoaBase):
    especialidade: str = Field(..., min_length=2, max_length=80, description="Área de especialidade técnica")


class TecnicoUpdate(BaseModel):
    nome: Optional[str] = Field(None, min_length=2, max_length=100)
    email: Optional[str] = Field(None, min_length=5, max_length=120)
    especialidade: Optional[str] = Field(None, min_length=2, max_length=80)


class TecnicoResponse(TecnicoCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)


class ChamadoCreate(BaseModel):
    tipo: TipoChamadoLiteral = Field(..., description="Tipo do chamado: hardware, software ou rede")
    titulo: str = Field(..., min_length=3, max_length=120, description="Título resumido do problema")
    descricao: str = Field(..., min_length=5, description="Detalhamento técnico da solicitação")
    solicitante_id: int = Field(..., description="Identificador do solicitante")
    tecnico_id: int = Field(..., description="Identificador do técnico responsável")
    equipamento: Optional[str] = Field(None, description="Obrigatório para chamados de hardware")
    sistema: Optional[str] = Field(None, description="Obrigatório para chamados de software")
    localizacao: Optional[str] = Field(None, description="Obrigatório para chamados de rede")


class ChamadoUpdate(BaseModel):
    titulo: Optional[str] = Field(None, min_length=3, max_length=120)
    descricao: Optional[str] = Field(None, min_length=5)
    tecnico_id: Optional[int] = None


class ChamadoFechamento(BaseModel):
    solucao: str = Field(..., min_length=5, description="Solução aplicada para encerrar o chamado")


class ChamadoResponse(BaseModel):
    id: int
    tipo: TipoChamadoLiteral
    titulo: str
    descricao: str
    solicitante_id: int
    tecnico_id: int
    status: StatusChamadoLiteral
    data_abertura: datetime
    prazo_sla: datetime
    prazo_sla_horas: Optional[int] = None
    fora_do_prazo: bool
    equipamento: Optional[str] = None
    sistema: Optional[str] = None
    localizacao: Optional[str] = None
    solucao: Optional[str] = None
    data_fechamento: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)