"""Sobe o servidor_mcp.py via stdio, exercita as tools e imprime UM envelope JSON.

O stdout contém só o JSON (é o que o autograder lê); qualquer log vai para o stderr.
"""
import asyncio
import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVIDOR = Path(__file__).resolve().parent / "servidor_mcp.py"


def _extrair(resultado):
    """Converte o resultado de call_tool em objeto Python, qualquer que seja a versão do SDK."""
    estruturado = getattr(resultado, "structuredContent", None) or getattr(
        resultado, "structured_content", None
    )
    if isinstance(estruturado, dict):
        # FastMCP embrulha retornos que não são dict (ex.: list) em {"result": ...}
        if set(estruturado) == {"result"}:
            return estruturado["result"]
        return estruturado
    textos = [c.text for c in resultado.content if getattr(c, "type", "") == "text"]
    if len(textos) == 1:
        return json.loads(textos[0])
    # SDKs antigos devolvem cada item de uma lista como um bloco de texto separado
    return [json.loads(t) for t in textos]


async def main() -> dict:
    # sys.executable garante o mesmo Python (e venv) que rodou este script
    params = StdioServerParameters(command=sys.executable, args=[str(SERVIDOR)])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()
            nomes = [t.name for t in tools.tools]

            criar = await session.call_tool("criar_tarefa", {"titulo": "tarefa via mcp"})
            listar = await session.call_tool("listar_tarefas", {})

            listar_resultado = _extrair(listar)
            if isinstance(listar_resultado, dict):
                listar_resultado = [listar_resultado]

            return {
                "tools": nomes,
                "criar_resultado": _extrair(criar),
                "listar_resultado": listar_resultado,
            }


if __name__ == "__main__":
    print(json.dumps(asyncio.run(main()), ensure_ascii=False))
