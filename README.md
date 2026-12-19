# Exercício 4.2 — MCP server local que consome a API (4.1)

**Aluno:** Joaquim Carvalho Filho
**Disciplina:** IDP-TD 2026

---

## O que este projeto faz

Um **MCP server local** que expõe tools para um agente de IA criar e listar
tarefas, implementadas chamando a **API REST do Exercício 4.1**
(`http://localhost:8000`).

```
Agente / LLM ──MCP──▶ servidor_mcp.py ──HTTP──▶ API 4.1
```

## Estrutura

- [servidor_mcp.py](servidor_mcp.py) — MCP server com as tools `criar_tarefa` e `listar_tarefas`
- [cliente_teste.py](cliente_teste.py) — sobe o server via stdio, exercita as tools e imprime o envelope JSON
- [requirements.txt](requirements.txt) — `mcp`, `httpx`
- [`.autograde-exercise`](.autograde-exercise) — marcador do autograder (conteúdo: `4.2`)

## Tools expostas

| Tool | Assinatura | O que faz |
|---|---|---|
| `criar_tarefa` | `criar_tarefa(titulo: str) -> dict` | `POST /tarefas` na API e devolve a tarefa criada |
| `listar_tarefas` | `listar_tarefas() -> list` | `GET /tarefas` na API e devolve a lista |

## Como rodar

```bash
# Terminal A — API do 4.1 (reinicie p/ store limpo)
uvicorn app.main:app --port 8000

# Terminal B — neste repo
pip install -r requirements.txt
python cliente_teste.py
```

## Como validar

Com a API do 4.1 no ar:

```bash
autograde validar 4.2
```

## Decisões de implementação

- **FastMCP** (SDK oficial `mcp`): os decoradores `@mcp.tool()` geram o schema
  de cada tool a partir da assinatura e da docstring, que é o que o agente vê na
  descoberta (`tools/list`).
- **Compatível com o SDK `mcp` 1.x e 2.x**: no 2.x o `FastMCP` foi renomeado para
  `MCPServer`, então o import tenta um e, se não achar, usa o outro. Testado com
  `mcp` 1.30 e 2.3.
- As tools **não guardam estado**: toda chamada vai à API REST, que continua
  sendo a única fonte do dado. `raise_for_status()` transforma erros HTTP em
  erro da tool, em vez de devolver lixo ao agente.
- O server chama a API por `127.0.0.1`, e não `localhost`: no Windows, `localhost`
  tenta IPv6 primeiro e somava cerca de 2 s por chamada. Com isso e um único
  `httpx.Client` reutilizado, o teste caiu de quase 8 s para cerca de 3 s.
- O `cliente_teste.py` lança o server com o **mesmo interpretador** que o rodou
  (`sys.executable`), para funcionar dentro de um venv no Windows, e lê o
  resultado de `call_tool` tanto pelo conteúdo estruturado quanto pelo texto,
  para não depender da versão do SDK.

## Reflexão — o que o MCP abstraiu

O MCP tornou o **protocolo HTTP** irrelevante para quem chama: o agente não
precisa saber a URL, o verbo (`POST`/`GET`), os cabeçalhos, o formato do corpo
nem os códigos de status, só que existe uma tool `criar_tarefa(titulo)`.
Assim como o IP é a "cintura fina" da internet, o MCP é o contrato único entre
M agentes e N ferramentas (M + N integrações em vez de M × N).
