import os
from datetime import datetime, timedelta
import pytest
from app.controllers.pessoa_controller import PessoaController
from app.controllers.chamado_controller import ChamadoController
from app.models.excecoes import ConflitoError, NaoEncontradoError, DadoInvalidoError
from app.data.repositorio import RepositorioJson
from app.models.tipos_chamado import Hardware, Software, Rede
from app.models.solicitante import Solicitante
from app.models.tecnico import Tecnico


def test_pessoa_controller_crud(tmp_path):
    repo_s = str(tmp_path / "solicitantes.json")
    repo_t = str(tmp_path / "tecnicos.json")
    real_controller = PessoaController(
        repo_solicitantes=RepositorioJson(repo_s),
        repo_tecnicos=RepositorioJson(repo_t)
    )

    # Criar Solicitante
    sol = real_controller.criar_solicitante("Ana", "ana@email.com", "Financeiro")
    assert sol["id"] == 1
    assert sol["nome"] == "Ana"
    assert sol["departamento"] == "Financeiro"

    # Buscar
    assert real_controller.buscar_solicitante(1)["nome"] == "Ana"

    # Conflito de email
    with pytest.raises(ConflitoError):
        real_controller.criar_solicitante("Ana 2", "ana@email.com", "RH")

    # Atualizar
    atualizado = real_controller.atualizar_solicitante(1, nome="Ana Paula")
    assert atualizado["nome"] == "Ana Paula"

    # Técnico
    tec = real_controller.criar_tecnico("Carlos", "carlos@email.com", "Hardware")
    assert tec["id"] == 1
    assert tec["especialidade"] == "Hardware"

    assert real_controller.buscar_tecnico(1)["nome"] == "Carlos"

    real_controller.remover_solicitante(1)
    with pytest.raises(NaoEncontradoError):
        real_controller.buscar_solicitante(1)


def test_chamado_controller_criacao_e_listagem(tmp_path):
    repo_s = str(tmp_path / "solicitantes.json")
    repo_t = str(tmp_path / "tecnicos.json")
    repo_c = str(tmp_path / "chamados.json")

    pessoa_ctrl = PessoaController(
        repo_solicitantes=RepositorioJson(repo_s),
        repo_tecnicos=RepositorioJson(repo_t)
    )
    chamado_ctrl = ChamadoController(
        repo_chamados=RepositorioJson(repo_c),
        pessoa_controller=pessoa_ctrl
    )

    sol = pessoa_ctrl.criar_solicitante("Maria", "maria@email.com", "TI")
    tec = pessoa_ctrl.criar_tecnico("João", "joao@email.com", "Redes")

    ch1 = chamado_ctrl.criar_chamado(
        tipo="hardware",
        titulo="Computador não liga",
        descricao="Fonte queimada",
        solicitante_id=sol["id"],
        tecnico_id=tec["id"],
        equipamento="PC-01"
    )
    assert ch1["id"] == 1
    assert ch1["tipo"] == "hardware"
    assert ch1["titulo"] == "Computador não liga"
    assert ch1["equipamento"] == "PC-01"
    assert ch1["status"] == "ABERTO"

    ch2 = chamado_ctrl.criar_chamado(
        tipo="rede",
        titulo="Sem internet",
        descricao="Cabo desconectado",
        solicitante_id=sol["id"],
        tecnico_id=tec["id"],
        localizacao="Sala 101"
    )
    assert ch2["id"] == 2
    assert ch2["tipo"] == "rede"

    # Listar todos
    todos = chamado_ctrl.listar_chamados()
    assert len(todos) == 2

    # Filtrar por tipo
    hardware_list = chamado_ctrl.listar_chamados(tipo="hardware")
    assert len(hardware_list) == 1
    assert hardware_list[0]["id"] == 1

    # Filtrar por status
    abertos = chamado_ctrl.listar_chamados(status="ABERTO")
    assert len(abertos) == 2

    # Filtrar por tecnico_id
    por_tec = chamado_ctrl.listar_chamados(tecnico_id=tec["id"])
    assert len(por_tec) == 2


def test_limite_chamados_abertos_tecnico(tmp_path):
    repo_s = str(tmp_path / "solicitantes.json")
    repo_t = str(tmp_path / "tecnicos.json")
    repo_c = str(tmp_path / "chamados.json")

    pessoa_ctrl = PessoaController(
        repo_solicitantes=RepositorioJson(repo_s),
        repo_tecnicos=RepositorioJson(repo_t)
    )
    chamado_ctrl = ChamadoController(
        repo_chamados=RepositorioJson(repo_c),
        pessoa_controller=pessoa_ctrl
    )

    sol = pessoa_ctrl.criar_solicitante("Ana", "ana@email.com", "Admin")
    tec = pessoa_ctrl.criar_tecnico("Pedro", "pedro@email.com", "Suporte")

    # Abrir 5 chamados (limite máximo)
    for i in range(5):
        chamado_ctrl.criar_chamado(
            tipo="software",
            titulo=f"Erro {i+1}",
            descricao=f"Descrição detalhada {i+1}",
            solicitante_id=sol["id"],
            tecnico_id=tec["id"],
            sistema="Office"
        )

    # O 6º chamado aberto para o mesmo técnico deve levantar ConflitoError
    with pytest.raises(ConflitoError):
        chamado_ctrl.criar_chamado(
            tipo="software",
            titulo="Erro 6",
            descricao="Descrição detalhada 6",
            solicitante_id=sol["id"],
            tecnico_id=tec["id"],
            sistema="Office"
        )


def test_sla_e_fora_do_prazo(tmp_path):
    repo_s = str(tmp_path / "solicitantes.json")
    repo_t = str(tmp_path / "tecnicos.json")
    repo_c = str(tmp_path / "chamados.json")

    pessoa_ctrl = PessoaController(
        repo_solicitantes=RepositorioJson(repo_s),
        repo_tecnicos=RepositorioJson(repo_t)
    )
    chamado_ctrl = ChamadoController(
        repo_chamados=RepositorioJson(repo_c),
        pessoa_controller=pessoa_ctrl
    )

    sol = pessoa_ctrl.criar_solicitante("Carlos", "carlos@email.com", "RH")
    tec = pessoa_ctrl.criar_tecnico("Lucia", "lucia@email.com", "Infra")

    passado = datetime.now() - timedelta(hours=30)
    ch = Hardware(
        id=1,
        titulo="Servidor com defeito",
        descricao="Placa mãe queimada",
        solicitante=Solicitante(**sol),
        tecnico=Tecnico(**tec),
        data_abertura=passado,
        equipamento="Rack 02"
    )

    assert ch.prazo_sla() == 24
    assert ch.esta_fora_do_prazo() is True

    # Verificar listar_fora_do_prazo no controller
    chamado_ctrl._repo_chamados.salvar(ch.to_dict())
    fora = chamado_ctrl.listar_fora_do_prazo()
    assert len(fora) == 1
    assert fora[0]["id"] == 1
    assert fora[0]["horas_atraso"] > 0


