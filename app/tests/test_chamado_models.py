from datetime import datetime, timedelta
import pytest

from app.models.chamado import Chamado
from app.models.excecoes import ConflitoError, DadoInvalidoError
from app.models.solicitante import Solicitante
from app.models.tecnico import Tecnico
from app.models.tipos_chamado import Hardware, Rede, Software


def _criar_pessoas():
    solicitante = Solicitante(id=1, nome="Carlos Lima", email="carlos@fatec.sp.gov.br", departamento="ADS")
    tecnico = Tecnico(id=1, nome="Ana Souza", email="ana@fatec.sp.gov.br", especialidade="Infraestrutura")
    return solicitante, tecnico


def test_chamado_abstrato_nao_pode_ser_instanciado():
    sol, tec = _criar_pessoas()
    with pytest.raises(TypeError):
        Chamado(titulo="Erro", descricao="Falha geral", solicitante=sol, tecnico=tec)


def test_subclasses_chamado_sla_polimorfico():
    sol, tec = _criar_pessoas()
    hw = Hardware(id=1, titulo="Monitor", descricao="Sem vídeo", solicitante=sol, tecnico=tec, equipamento="Dell 24")
    sw = Software(id=2, titulo="VS Code", descricao="Erro extensão", solicitante=sol, tecnico=tec, sistema="VS Code")
    rd = Rede(id=3, titulo="Wi-Fi", descricao="Sem sinal", solicitante=sol, tecnico=tec, localizacao="Lab 02")

    assert hw.prazo_sla() == 24
    assert sw.prazo_sla() == 12
    assert rd.prazo_sla() == 4
    assert hw.to_dict()["equipamento"] == "Dell 24"
    assert sw.to_dict()["sistema"] == "VS Code"
    assert rd.to_dict()["localizacao"] == "Lab 02"


def test_validacoes_campos_obrigatorios_chamado():
    sol, tec = _criar_pessoas()
    with pytest.raises(DadoInvalidoError):
        Hardware(titulo="", descricao="Desc", solicitante=sol, tecnico=tec)
    with pytest.raises(DadoInvalidoError):
        Software(titulo="Titulo", descricao="   ", solicitante=sol, tecnico=tec)
    with pytest.raises(DadoInvalidoError):
        Rede(titulo="Titulo", descricao="Desc", solicitante=None, tecnico=tec)
    with pytest.raises(DadoInvalidoError):
        Hardware(titulo="Titulo", descricao="Desc", solicitante=sol, tecnico=tec, equipamento="")


def test_fechamento_chamado_e_verificacao_sla():
    sol, tec = _criar_pessoas()
    abertura_antiga = datetime.now() - timedelta(hours=5)
    chamado = Rede(
        id=10,
        titulo="Queda Switch",
        descricao="Switch sem resposta",
        solicitante=sol,
        tecnico=tec,
        data_abertura=abertura_antiga,
        localizacao="Bloco A",
    )

    assert chamado.esta_fora_do_prazo() is True

    with pytest.raises(DadoInvalidoError):
        chamado.fechar("   ")

    chamado.fechar("Switch reiniciado e porta reconfigurada.")
    assert chamado.status == "fechado"
    assert chamado.solucao == "Switch reiniciado e porta reconfigurada."

    with pytest.raises(ConflitoError):
        chamado.fechar("Nova tentativa")