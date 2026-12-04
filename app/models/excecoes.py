class ErroNegocio(Exception):
    """Classe base para exceções de regra de negócio do sistema."""

    def __init__(self, mensagem: str, status_code: int = 400):
        super().__init__(mensagem)
        self.mensagem = mensagem
        self.status_code = status_code


class NaoEncontradoError(ErroNegocio):
    """Recurso solicitado não foi encontrado (HTTP 404)."""

    def __init__(self, mensagem: str = "Recurso não encontrado."):
        super().__init__(mensagem, status_code=404)


class ConflitoError(ErroNegocio):
    """Conflito com regra de negócio ou estado atual (HTTP 409)."""

    def __init__(self, mensagem: str = "Conflito de regra de negócio."):
        super().__init__(mensagem, status_code=409)


class DadoInvalidoError(ErroNegocio):
    """Dado informado viola validação de domínio (HTTP 422)."""

    def __init__(self, mensagem: str = "Dado inválido."):
        super().__init__(mensagem, status_code=422)