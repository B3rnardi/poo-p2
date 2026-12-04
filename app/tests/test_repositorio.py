import os
import pytest
from app.data.repositorio import RepositorioInterface, RepositorioJson


def test_repositorio_interface_is_abstract():
    with pytest.raises(TypeError):
        RepositorioInterface()


def test_repositorio_json_crud(tmp_path):
    arquivo = tmp_path / "dados" / "test_repo.json"
    repo = RepositorioJson(str(arquivo))

    # Listar vazio
    assert repo.listar() == []

    # Salvar
    item1 = {"id": 1, "nome": "Item Um"}
    item2 = {"id": 2, "nome": "Item Dois"}
    repo.salvar(item1)
    repo.salvar(item2)

    assert len(repo.listar()) == 2

    # Buscar por ID
    assert repo.buscar_por_id(1) == item1
    assert repo.buscar_por_id(2) == item2
    assert repo.buscar_por_id(999) is None

    # Atualizar
    item1_atualizado = {"id": 1, "nome": "Item Um Atualizado"}
    assert repo.atualizar(1, item1_atualizado) == item1_atualizado
    assert repo.buscar_por_id(1) == item1_atualizado
    assert repo.atualizar(999, {"id": 999}) is None

    # Remover
    assert repo.remover(1) is True
    assert repo.remover(999) is False
    assert len(repo.listar()) == 1
    assert repo.buscar_por_id(1) is None


def test_repositorio_json_corrupted_file(tmp_path):
    arquivo = tmp_path / "corrupt.json"
    with open(arquivo, "w", encoding="utf-8") as f:
        f.write("{ invalid json")

    repo = RepositorioJson(str(arquivo))
    assert repo.listar() == []

def test_repositorio_json_persistencia_entre_instancias(tmp_path):
    arquivo = tmp_path / "persistencia.json"
    repo_instancia_1 = RepositorioJson(str(arquivo))
    repo_instancia_1.salvar({"id": 1, "tipo": "rede", "titulo": "Queda de rede", "status": "aberto"})

    # Simula reinicialização criando uma nova instância apontando para o mesmo arquivo
    repo_instancia_2 = RepositorioJson(str(arquivo))
    registros = repo_instancia_2.listar()
    assert len(registros) == 1
    assert registros[0]["titulo"] == "Queda de rede"
