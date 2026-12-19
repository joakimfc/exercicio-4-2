"""MCP server (stdio) que expõe a TODO list do Exercício 4.1 como tools.

Agente / LLM ──MCP──▶ este server ──HTTP──▶ API 4.1 (localhost:8000)
"""
import logging

import httpx

try:  # SDK mcp 1.x (o do tutorial)
    from mcp.server.fastmcp import FastMCP as Servidor
except ImportError:  # SDK mcp 2.x renomeou FastMCP para MCPServer
    from mcp.server.mcpserver import MCPServer as Servidor

# 127.0.0.1 em vez de localhost: no Windows, localhost tenta IPv6 (::1) primeiro e
# perde ~2 s por chamada, porque o uvicorn escuta só em IPv4.
API = "http://127.0.0.1:8000"
http = httpx.Client(base_url=API, timeout=10)  # um cliente só, reutilizado pelas tools
logging.getLogger("httpx").setLevel(logging.WARNING)  # sem log por requisição no stderr

mcp = Servidor("tarefas-mcp")


@mcp.tool()
def criar_tarefa(titulo: str) -> dict:
    """Cria uma tarefa na API e devolve o objeto criado."""
    resp = http.post("/tarefas", json={"titulo": titulo})
    resp.raise_for_status()
    return resp.json()


@mcp.tool()
def listar_tarefas() -> list:
    """Lista todas as tarefas cadastradas na API."""
    resp = http.get("/tarefas")
    resp.raise_for_status()
    return resp.json()


if __name__ == "__main__":
    mcp.run()  # transporte stdio por padrão
