from fastapi import FastAPI
from app.routes import pessoas, chamados

app = FastAPI(
    title="Sistema de Gerenciamento de Chamados de TI do Campus",
    description="API REST para abertura, acompanhamento e encerramento de chamados de TI.",
    version="1.0.0",
)

app.include_router(pessoas.router)
app.include_router(chamados.router)


@app.get("/", tags=["Status"])
def root():
    return {"status": "online", "mensagem": "API de Chamados de TI em execução"}