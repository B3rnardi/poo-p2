import os
import pytest
from app.controllers.pessoa_controller import PessoaController
from app.controllers.chamado_controller import ChamadoController
from app.models.excecoes import ConflitoError, NaoEncontradoError, DadoInvalidoError


def test_pessoa_controller_crud(tmp_path):
    repo_s = str(tmp_path / "solicitantes.json")
    repo_t = str(tmp_path / "tecnicos.json")
    controller = PessoaController(
        repo_solicitantes=type('obj', (object,), {
            'listar': lambda self: [],
            'buscar_por_id': lambda self, id: None,
            'salvar': lambda self, d: d,
            'atualizar': lambda self, id, d: d,
            'remover': lambda self, id: True
        })(),
        repo_tecnicos=type('obj', (object,), {
            'listar': lambda self: [],
            'buscar_por_id': lambda self, id: None,
            'salvar': lambda self, d: d,
            'atualizar': lambda self, id, d: d,
            'remover': lambda self, id: True
        })()
    )
    # Using real repos with tmp_path
    from app.data.repositorio import RepositorioJson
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
