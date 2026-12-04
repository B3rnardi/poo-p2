from abc import ABC, abstractmethod
import json
import os
from typing import Any, Optional


class RepositorioInterface(ABC):
    """Interface abstrata (contrato) para o padrão Repositório."""

    @abstractmethod
    def listar(self) -> list[dict[str, Any]]:
        """Retorna todos os registros armazenados."""
        pass

    @abstractmethod
    def buscar_por_id(self, id: int) -> Optional[dict[str, Any]]:
        """Busca um registro pelo seu ID."""
        pass

    @abstractmethod
    def salvar(self, dado: dict[str, Any]) -> dict[str, Any]:
        """Salva um novo registro."""
        pass

    @abstractmethod
    def atualizar(self, id: int, dado: dict[str, Any]) -> Optional[dict[str, Any]]:
        """Atualiza um registro existente."""
        pass

    @abstractmethod
    def remover(self, id: int) -> bool:
        """Remove um registro pelo ID."""
        pass


class RepositorioJson(RepositorioInterface):
    """Repositório concreto para persistência de dados em arquivos JSON."""

    def __init__(self, caminho_arquivo: str):
        self._caminho_arquivo = caminho_arquivo
        self._garantir_arquivo()

    def _garantir_arquivo(self) -> None:
        diretorio = os.path.dirname(self._caminho_arquivo)
        if diretorio and not os.path.exists(diretorio):
            os.makedirs(diretorio, exist_ok=True)
        if not os.path.exists(self._caminho_arquivo):
            with open(self._caminho_arquivo, "w", encoding="utf-8") as f:
                json.dump([], f, ensure_ascii=False, indent=4)

    def _carregar(self) -> list[dict[str, Any]]:
        if not os.path.exists(self._caminho_arquivo):
            self._garantir_arquivo()
            return []
        try:
            with open(self._caminho_arquivo, "r", encoding="utf-8") as f:
                conteudo = f.read()
                if not conteudo.strip():
                    return []
                return json.loads(conteudo)
        except (json.JSONDecodeError, IOError):
            return []

    def _salvar_dados(self, dados: list[dict[str, Any]]) -> None:
        diretorio = os.path.dirname(self._caminho_arquivo)
        if diretorio and not os.path.exists(diretorio):
            os.makedirs(diretorio, exist_ok=True)
        with open(self._caminho_arquivo, "w", encoding="utf-8") as f:
            json.dump(dados, f, ensure_ascii=False, indent=4)

    def listar(self) -> list[dict[str, Any]]:
        return self._carregar()

    def buscar_por_id(self, id: int) -> Optional[dict[str, Any]]:
        dados = self._carregar()
        for item in dados:
            if item.get("id") == id:
                return item
        return None

    def salvar(self, dado: dict[str, Any]) -> dict[str, Any]:
        dados = self._carregar()
        dados.append(dado)
        self._salvar_dados(dados)
        return dado

    def atualizar(self, id: int, dado: dict[str, Any]) -> Optional[dict[str, Any]]:
        dados = self._carregar()
        for i, item in enumerate(dados):
            if item.get("id") == id:
                dados[i] = dado
                self._salvar_dados(dados)
                return dado
        return None

    def remover(self, id: int) -> bool:
        dados = self._carregar()
        novos_dados = [item for item in dados if item.get("id") != id]
        if len(novos_dados) < len(dados):
            self._salvar_dados(novos_dados)
            return True
        return False
