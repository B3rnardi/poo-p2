from typing import Optional
from fastapi import APIRouter, HTTPException, Query, status

from app.controllers.chamado_controller import ChamadoController
from app.models.excecoes import ErroNegocio
from app.models.schemas import (
    ChamadoCreate,
    ChamadoFechamento,
    ChamadoResponse,
    ChamadoUpdate,
    TipoChamadoLiteral,
)

router = APIRouter(prefix="/chamados", tags=["Chamados"])
controller = ChamadoController()


@router.get("", response_model=list[ChamadoResponse], status_code=status.HTTP_200_OK)
def listar_chamados(
    tipo: Optional[TipoChamadoLiteral] = Query(
        None, description="Filtrar por tipo (hardware, software ou rede)"
    ),
):
    try:
        return controller.listar_chamados(tipo=tipo)
    except ErroNegocio as e:
        raise HTTPException(status_code=e.status_code, detail=e.mensagem)


@router.get("/fora-do-prazo", response_model=list[ChamadoResponse], status_code=status.HTTP_200_OK)
def listar_chamados_fora_do_prazo():
    try:
        return controller.listar_fora_do_prazo()
    except ErroNegocio as e:
        raise HTTPException(status_code=e.status_code, detail=e.mensagem)


@router.get("/{chamado_id}", response_model=ChamadoResponse, status_code=status.HTTP_200_OK)
def buscar_chamado(chamado_id: int):
    try:
        return controller.buscar_chamado(chamado_id)
    except ErroNegocio as e:
        raise HTTPException(status_code=e.status_code, detail=e.mensagem)


@router.post("", response_model=ChamadoResponse, status_code=status.HTTP_201_CREATED)
def criar_chamado(dados: ChamadoCreate):
    try:
        return controller.criar_chamado(
            tipo=dados.tipo,
            titulo=dados.titulo,
            descricao=dados.descricao,
            solicitante_id=dados.solicitante_id,
            tecnico_id=dados.tecnico_id,
            detalhe_especifico=dados.detalhe_especifico,
        )
    except ErroNegocio as e:
        raise HTTPException(status_code=e.status_code, detail=e.mensagem)


@router.put("/{chamado_id}", response_model=ChamadoResponse, status_code=status.HTTP_200_OK)
def atualizar_chamado(chamado_id: int, dados: ChamadoUpdate):
    try:
        return controller.atualizar_chamado(
            chamado_id,
            titulo=dados.titulo,
            descricao=dados.descricao,
            tecnico_id=dados.tecnico_id,
        )
    except ErroNegocio as e:
        raise HTTPException(status_code=e.status_code, detail=e.mensagem)


@router.patch("/{chamado_id}/fechar", response_model=ChamadoResponse, status_code=status.HTTP_200_OK)
def fechar_chamado(chamado_id: int, dados: ChamadoFechamento):
    try:
        return controller.fechar_chamado(chamado_id, solucao=dados.solucao)
    except ErroNegocio as e:
        raise HTTPException(status_code=e.status_code, detail=e.mensagem)


@router.delete("/{chamado_id}", status_code=status.HTTP_204_NO_CONTENT)
def remover_chamado(chamado_id: int):
    try:
        controller.remover_chamado(chamado_id)
    except ErroNegocio as e:
        raise HTTPException(status_code=e.status_code, detail=e.mensagem)