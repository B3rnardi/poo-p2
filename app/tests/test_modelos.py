import os
import pytest
from app.models.excecoes import DadoInvalidoError
from app.models.solicitante import Solicitante
from app.models.tecnico import Tecnico
from app.data.repositorio import RepositorioJson


def test_solicitante_valido():
    sol = Solicitante(id=1, nome="Maria Silva", email="maria@email.com", departamento="TI")
    assert sol.id == 1
    assert sol.nome == "Maria Silva"
    assert sol.email == "maria@email.com"
    assert sol.departamento == "TI"
    assert sol.to_dict() == {
        "id": 1,
        "nome": "Maria Silva",
        "email": "maria@email.com",
        "departamento": "TI",
    }


def test_solicitante_nome_invalido():
    with pytest.raises(DadoInvalidoError):
        Solicitante(id=1, nome="", email="maria@email.com", departamento="TI")
    with pytest.raises(DadoInvalidoError):
        Solicitante(id=1, nome="A", email="maria@email.com", departamento="TI")


def test_solicitante_email_invalido():
    with pytest.raises(DadoInvalidoError):
        Solicitante(id=1, nome="Maria", email="invalido", departamento="TI")


def test_tecnico_valido():
    tec = Tecnico(id=2, nome="João Souza", email="joao@email.com", especialidade="Redes")
    assert tec.id == 2
    assert tec.nome == "João Souza"
    assert tec.email == "joao@email.com"
    assert tec.especialidade == "Redes"
    assert tec.to_dict() == {
        "id": 2,
        "nome": "João Souza",
        "email": "joao@email.com",
        "especialidade": "Redes",
    }


def test_tecnico_especialidade_invalida():
    with pytest.raises(DadoInvalidoError):
        Tecnico(id=2, nome="João", email="joao@email.com", especialidade="")


def test_repositorio_json(tmp_path):
    arquivo = tmp_path / "test_repo.json"
    repo = RepositorioJson(str(arquivo))

    assert repo.listar() == []

    dado = {"id": 1, "nome": "Teste"}
    repo.salvar(dado)
    assert repo.listar() == [dado]
    assert repo.buscar_por_id(1) == dado
    assert repo.buscar_por_id(99) is None

    dado_atualizado = {"id": 1, "nome": "Teste Atualizado"}
    repo.atualizar(1, dado_atualizado)
    assert repo.buscar_por_id(1) == dado_atualizado

    assert repo.remover(1) is True
    assert repo.remover(99) is False
    assert repo.listar() == []
