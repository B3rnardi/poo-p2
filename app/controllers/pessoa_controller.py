from app.data.repositorio import RepositorioJson
from app.models.excecoes import ConflitoError, NaoEncontradoError
from app.models.solicitante import Solicitante
from app.models.tecnico import Tecnico


class PessoaController:
    """Controlador responsável pelo CRUD de Solicitantes e Técnicos."""

    def __init__(
        self,
        repo_solicitantes: RepositorioJson | None = None,
        repo_tecnicos: RepositorioJson | None = None,
    ):
        self._repo_solicitantes = repo_solicitantes or RepositorioJson("app/data/solicitantes.json")
        self._repo_tecnicos = repo_tecnicos or RepositorioJson("app/data/tecnicos.json")

    # ==================== SOLICITANTES ====================

    def listar_solicitantes(self) -> list[dict]:
        return self._repo_solicitantes.listar()

    def buscar_solicitante(self, solicitante_id: int) -> dict:
        dado = self._repo_solicitantes.buscar_por_id(solicitante_id)
        if not dado:
            raise NaoEncontradoError(f"Solicitante com id {solicitante_id} não encontrado.")
        return dado

    def criar_solicitante(self, nome: str, email: str, departamento: str) -> dict:
        existentes = self._repo_solicitantes.listar()
        if any(s.get("email", "").lower() == email.strip().lower() for s in existentes):
            raise ConflitoError(f"Já existe um solicitante cadastrado com o e-mail '{email}'.")

        novo_id = max((s.get("id", 0) for s in existentes), default=0) + 1
        solicitante = Solicitante(
            id=novo_id,
            nome=nome,
            email=email,
            departamento=departamento,
        )
        dados = solicitante.to_dict()
        self._repo_solicitantes.salvar(dados)
        return dados

    def atualizar_solicitante(
        self,
        solicitante_id: int,
        nome: str | None = None,
        email: str | None = None,
        departamento: str | None = None,
    ) -> dict:
        atual = self.buscar_solicitante(solicitante_id)

        novo_email = email if email is not None else atual["email"]
        existentes = self._repo_solicitantes.listar()
        if any(
            s.get("id") != solicitante_id and s.get("email", "").lower() == novo_email.strip().lower()
            for s in existentes
        ):
            raise ConflitoError(f"Já existe outro solicitante com o e-mail '{novo_email}'.")

        solicitante = Solicitante(
            id=solicitante_id,
            nome=nome if nome is not None else atual["nome"],
            email=novo_email,
            departamento=departamento if departamento is not None else atual["departamento"],
        )
        dados = solicitante.to_dict()
        self._repo_solicitantes.atualizar(solicitante_id, dados)
        return dados

    def remover_solicitante(self, solicitante_id: int) -> None:
        self.buscar_solicitante(solicitante_id)
        self._repo_solicitantes.remover(solicitante_id)

    # ==================== TÉCNICOS ====================

    def listar_tecnicos(self) -> list[dict]:
        return self._repo_tecnicos.listar()

    def buscar_tecnico(self, tecnico_id: int) -> dict:
        dado = self._repo_tecnicos.buscar_por_id(tecnico_id)
        if not dado:
            raise NaoEncontradoError(f"Técnico com id {tecnico_id} não encontrado.")
        return dado

    def criar_tecnico(self, nome: str, email: str, especialidade: str) -> dict:
        existentes = self._repo_tecnicos.listar()
        if any(t.get("email", "").lower() == email.strip().lower() for t in existentes):
            raise ConflitoError(f"Já existe um técnico cadastrado com o e-mail '{email}'.")

        novo_id = max((t.get("id", 0) for t in existentes), default=0) + 1
        tecnico = Tecnico(
            id=novo_id,
            nome=nome,
            email=email,
            especialidade=especialidade,
        )
        dados = tecnico.to_dict()
        self._repo_tecnicos.salvar(dados)
        return dados

    def atualizar_tecnico(
        self,
        tecnico_id: int,
        nome: str | None = None,
        email: str | None = None,
        especialidade: str | None = None,
    ) -> dict:
        atual = self.buscar_tecnico(tecnico_id)

        novo_email = email if email is not None else atual["email"]
        existentes = self._repo_tecnicos.listar()
        if any(
            t.get("id") != tecnico_id and t.get("email", "").lower() == novo_email.strip().lower()
            for t in existentes
        ):
            raise ConflitoError(f"Já existe outro técnico com o e-mail '{novo_email}'.")

        tecnico = Tecnico(
            id=tecnico_id,
            nome=nome if nome is not None else atual["nome"],
            email=novo_email,
            especialidade=especialidade if especialidade is not None else atual["especialidade"],
        )
        dados = tecnico.to_dict()
        self._repo_tecnicos.atualizar(tecnico_id, dados)
        return dados

    def remover_tecnico(self, tecnico_id: int) -> None:
        self.buscar_tecnico(tecnico_id)
        self._repo_tecnicos.remover(tecnico_id)