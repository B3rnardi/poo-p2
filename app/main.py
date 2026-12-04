from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes import chamados, pessoas

app = FastAPI(
    title="Sistema de Gestão de Chamados de TI (POO P2)",
    description="API REST para gerenciamento de chamados de suporte, técnicos e solicitantes.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chamados.router)
app.include_router(pessoas.router)


@app.get("/", tags=["Root"])
def root():
    return {"message": "API de Gestão de Chamados de TI rodando com sucesso!"}
