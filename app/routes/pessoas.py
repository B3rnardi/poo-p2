from fastapi import APIRouter, HTTPException, status

from app.controllers.pessoa_controller import PessoaController
from app.models.excecoes import ErroNegocio
from app.models.schemas import (
    SolicitanteCreate,
    SolicitanteResponse,
    SolicitanteUpdate,
    TecnicoCreate,
    TecnicoResponse,
    TecnicoUpdate,
)

router = APIRouter(prefix="/pessoas", tags=["Pessoas"])
controller = PessoaController()


# ==================== ROTAS DE SOLICITANTES ====================

@router.get("/solicitantes", response_model=list[SolicitanteResponse], status_code=status.HTTP_200_OK)
def listar_solicitantes():
    return controller.listar_solicitantes()


@router.get("/solicitantes/{solicitante_id}", response_model=SolicitanteResponse, status_code=status.HTTP_200_OK)
def buscar_solicitante(solicitante_id: int):
    try:
        return controller.buscar_solicitante(solicitante_id)
    except ErroNegocio as e:
        raise HTTPException(status_code=e.status_code, detail=e.mensagem)


@router.post("/solicitantes", response_model=SolicitanteResponse, status_code=status.HTTP_201_CREATED)
def criar_solicitante(dados: SolicitanteCreate):
    try:
        return controller.criar_solicitante(dados.nome, dados.email, dados.departamento)
    except ErroNegocio as e:
        raise HTTPException(status_code=e.status_code, detail=e.mensagem)


@router.put("/solicitantes/{solicitante_id}", response_model=SolicitanteResponse, status_code=status.HTTP_200_OK)
def atualizar_solicitante(solicitante_id: int, dados: SolicitanteUpdate):
    try:
        return controller.atualizar_solicitante(
            solicitante_id,
            nome=dados.nome,
            email=dados.email,
            departamento=dados.departamento,
        )
    except ErroNegocio as e:
        raise HTTPException(status_code=e.status_code, detail=e.mensagem)


@router.delete("/solicitantes/{solicitante_id}", status_code=status.HTTP_204_NO_CONTENT)
def remover_solicitante(solicitante_id: int):
    try:
        controller.remover_solicitante(solicitante_id)
    except ErroNegocio as e:
        raise HTTPException(status_code=e.status_code, detail=e.mensagem)


# ==================== ROTAS DE TÉCNICOS ====================

@router.get("/tecnicos", response_model=list[TecnicoResponse], status_code=status.HTTP_200_OK)
def listar_tecnicos():
    return controller.listar_tecnicos()


@router.get("/tecnicos/{tecnico_id}", response_model=TecnicoResponse, status_code=status.HTTP_200_OK)
def buscar_tecnico(tecnico_id: int):
    try:
        return controller.buscar_tecnico(tecnico_id)
    except ErroNegocio as e:
        raise HTTPException(status_code=e.status_code, detail=e.mensagem)


@router.post("/tecnicos", response_model=TecnicoResponse, status_code=status.HTTP_201_CREATED)
def criar_tecnico(dados: TecnicoCreate):
    try:
        return controller.criar_tecnico(dados.nome, dados.email, dados.especialidade)
    except ErroNegocio as e:
        raise HTTPException(status_code=e.status_code, detail=e.mensagem)


@router.put("/tecnicos/{tecnico_id}", response_model=TecnicoResponse, status_code=status.HTTP_200_OK)
def atualizar_tecnico(tecnico_id: int, dados: TecnicoUpdate):
    try:
        return controller.atualizar_tecnico(
            tecnico_id,
            nome=dados.nome,
            email=dados.email,
            especialidade=dados.especialidade,
        )
    except ErroNegocio as e:
        raise HTTPException(status_code=e.status_code, detail=e.mensagem)


@router.delete("/tecnicos/{tecnico_id}", status_code=status.HTTP_204_NO_CONTENT)
def remover_tecnico(tecnico_id: int):
    try:
        controller.remover_tecnico(tecnico_id)
    except ErroNegocio as e:
        raise HTTPException(status_code=e.status_code, detail=e.mensagem)