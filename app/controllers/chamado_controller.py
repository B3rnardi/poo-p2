from datetime import datetime, timedelta

from app.controllers.pessoa_controller import PessoaController
from app.data.repositorio import RepositorioJson
from app.models.chamado import Chamado
from app.models.excecoes import ConflitoError, DadoInvalidoError, NaoEncontradoError
from app.models.solicitante import Solicitante
from app.models.tecnico import Tecnico
from app.models.tipos_chamado import Hardware, Rede, Software


class ChamadoController:
    """Controlador responsável pelas regras de aplicação dos Chamados de TI."""

    LIMITE_CHAMADOS_ABERTOS = 5

    TIPOS_CHAMADO: dict[str, type[Chamado]] = {
        "hardware": Hardware,
        "software": Software,
        "rede": Rede,
    }

    ATRIBUTO_ESPECIFICO: dict[str, tuple[str, str]] = {
        "hardware": ("equipamento", "Não especificado"),
        "software": ("sistema", "Não especificado"),
        "rede": ("localizacao", "Não especificada"),
    }

    def __init__(
        self,
        repo_chamados: RepositorioJson | None = None,
        pessoa_controller: PessoaController | None = None,
    ):
        self._repo_chamados = repo_chamados or RepositorioJson("app/data/chamados.json")
        self._pessoa_controller = pessoa_controller or PessoaController()

    # ==================== AUXILIARES ====================

    def _validar_limite_tecnico(self, tecnico_id: int) -> None:
        abertos = [
            c
            for c in self._repo_chamados.listar()
            if str(c.get("status", "")).strip().upper() != "FECHADO"
            and (c.get("tecnico_id") == tecnico_id or c.get("tecnico", {}).get("id") == tecnico_id)
        ]
        if len(abertos) >= self.LIMITE_CHAMADOS_ABERTOS:
            raise ConflitoError(
                f"O técnico {tecnico_id} já atingiu o limite de "
                f"{self.LIMITE_CHAMADOS_ABERTOS} chamados abertos."
            )

    def _reconstruir_chamado(self, dado: dict) -> Chamado:
        tipo = dado.get("tipo", "").lower()
        classe = self.TIPOS_CHAMADO.get(tipo)
        if not classe:
            raise DadoInvalidoError(f"Tipo de chamado inválido: '{tipo}'.")

        solicitante_dict = dado["solicitante"]
        tecnico_dict = dado["tecnico"]

        solicitante = Solicitante(
            id=solicitante_dict["id"],
            nome=solicitante_dict["nome"],
            email=solicitante_dict["email"],
            departamento=solicitante_dict["departamento"],
        )
        tecnico = Tecnico(
            id=tecnico_dict["id"],
            nome=tecnico_dict["nome"],
            email=tecnico_dict["email"],
            especialidade=tecnico_dict["especialidade"],
        )

        chave_extra, padrao_extra = self.ATRIBUTO_ESPECIFICO[tipo]
        extras = {chave_extra: dado.get(chave_extra, padrao_extra)}

        return classe(
            id=dado["id"],
            titulo=dado["titulo"],
            descricao=dado["descricao"],
            solicitante=solicitante,
            tecnico=tecnico,
            data_abertura=dado.get("data_abertura"),
            status=dado.get("status", "aberto"),
            solucao=dado.get("solucao"),
            data_fechamento=dado.get("data_fechamento"),
            **extras,
        )

    # ==================== OPERAÇÕES ====================

    def listar_chamados(
        self,
        status: str | None = None,
        tipo: str | None = None,
        tecnico_id: int | None = None,
        solicitante_id: int | None = None,
        fora_do_prazo: bool | None = None,
    ) -> list[dict]:
        chamados = self._repo_chamados.listar()
        resultado = []
        for c in chamados:
            if status:
                st_norm = status.strip().upper()
                c_st = str(c.get("status", "")).strip().upper()
                if c_st != st_norm:
                    continue
            if tipo:
                tipo_norm = tipo.strip().lower()
                if tipo_norm not in self.TIPOS_CHAMADO:
                    raise DadoInvalidoError(
                        f"Tipo '{tipo}' inválido. Use: {', '.join(self.TIPOS_CHAMADO.keys())}."
                    )
                if c.get("tipo", "").lower() != tipo_norm:
                    continue
            if tecnico_id is not None:
                tec_id = c.get("tecnico_id") or c.get("tecnico", {}).get("id")
                if tec_id != tecnico_id:
                    continue
            if solicitante_id is not None:
                sol_id = c.get("solicitante_id") or c.get("solicitante", {}).get("id")
                if sol_id != solicitante_id:
                    continue
            if fora_do_prazo is not None:
                if c.get("fora_do_prazo") != fora_do_prazo:
                    continue
            resultado.append(c)
        return resultado

    def buscar_chamado(self, chamado_id: int) -> dict:
        dado = self._repo_chamados.buscar_por_id(chamado_id)
        if not dado:
            raise NaoEncontradoError(f"Chamado com id {chamado_id} não encontrado.")
        return dado

    def criar_chamado(
        self,
        tipo: str,
        titulo: str,
        descricao: str,
        solicitante_id: int,
        tecnico_id: int,
        detalhe_especifico: str | None = None,
        data_abertura: str | None = None,
        equipamento: str | None = None,
        sistema: str | None = None,
        localizacao: str | None = None,
    ) -> dict:
        tipo_norm = tipo.strip().lower()
        classe = self.TIPOS_CHAMADO.get(tipo_norm)
        if not classe:
            raise DadoInvalidoError(
                f"Tipo '{tipo}' inválido. Use: {', '.join(self.TIPOS_CHAMADO.keys())}."
            )

        solicitante_dict = self._pessoa_controller.buscar_solicitante(solicitante_id)
        tecnico_dict = self._pessoa_controller.buscar_tecnico(tecnico_id)
        self._validar_limite_tecnico(tecnico_id)

        existentes = self._repo_chamados.listar()
        novo_id = max((c.get("id", 0) for c in existentes), default=0) + 1

        solicitante = Solicitante(**solicitante_dict)
        tecnico = Tecnico(**tecnico_dict)

        chave_extra, padrao_extra = self.ATRIBUTO_ESPECIFICO[tipo_norm]
        detalhe = detalhe_especifico
        if tipo_norm == "hardware":
            detalhe = equipamento or detalhe_especifico
        elif tipo_norm == "software":
            detalhe = sistema or detalhe_especifico
        elif tipo_norm == "rede":
            detalhe = localizacao or detalhe_especifico

        extras = {chave_extra: detalhe or padrao_extra}

        chamado = classe(
            id=novo_id,
            titulo=titulo,
            descricao=descricao,
            solicitante=solicitante,
            tecnico=tecnico,
            data_abertura=data_abertura or datetime.now().isoformat(),
            **extras,
        )

        dados = chamado.to_dict()
        self._repo_chamados.salvar(dados)
        return dados

    def atualizar_chamado(
        self,
        chamado_id: int,
        titulo: str | None = None,
        descricao: str | None = None,
        tecnico_id: int | None = None,
    ) -> dict:
        dado_atual = self.buscar_chamado(chamado_id)
        if str(dado_atual.get("status", "")).strip().upper() == "FECHADO":
            raise ConflitoError("Não é possível alterar um chamado já fechado.")

        tec_atual_id = dado_atual.get("tecnico_id") or dado_atual.get("tecnico", {}).get("id")
        if tecnico_id is not None and tecnico_id != tec_atual_id:
            novo_tecnico = self._pessoa_controller.buscar_tecnico(tecnico_id)
            self._validar_limite_tecnico(tecnico_id)
            dado_atual["tecnico"] = novo_tecnico
            dado_atual["tecnico_id"] = tecnico_id

        chamado = self._reconstruir_chamado(dado_atual)

        if titulo is not None:
            chamado.titulo = titulo
        if descricao is not None:
            chamado.descricao = descricao

        dados_atualizados = chamado.to_dict()
        self._repo_chamados.atualizar(chamado_id, dados_atualizados)
        return dados_atualizados

    def fechar_chamado(self, chamado_id: int, solucao: str) -> dict:
        dado_atual = self.buscar_chamado(chamado_id)
        if str(dado_atual.get("status", "")).strip().upper() == "FECHADO":
            raise ConflitoError(f"O chamado {chamado_id} já está fechado.")

        chamado = self._reconstruir_chamado(dado_atual)
        chamado.fechar(solucao)

        dados_atualizados = chamado.to_dict()
        self._repo_chamados.atualizar(chamado_id, dados_atualizados)
        return dados_atualizados

    def remover_chamado(self, chamado_id: int) -> None:
        self.buscar_chamado(chamado_id)
        self._repo_chamados.remover(chamado_id)

    def listar_fora_do_prazo(self, referencia: datetime | None = None) -> list[dict]:
        """Retorna chamados abertos cujo tempo decorrido ultrapassou o prazo_sla() polimórfico."""
        agora = referencia or datetime.now()
        fora_do_prazo = []

        for dado in self._repo_chamados.listar():
            if str(dado.get("status", "")).strip().upper() == "FECHADO":
                continue

            chamado = self._reconstruir_chamado(dado)
            data_abertura = (
                datetime.fromisoformat(chamado.data_abertura)
                if isinstance(chamado.data_abertura, str)
                else chamado.data_abertura
            )
            limite = data_abertura + timedelta(hours=chamado.prazo_sla())

            if agora > limite:
                horas_atraso = round((agora - limite).total_seconds() / 3600, 2)
                item = chamado.to_dict()
                item["horas_atraso"] = horas_atraso
                fora_do_prazo.append(item)

        return fora_do_prazo