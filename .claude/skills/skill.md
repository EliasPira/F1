# Skill: Desenvolvimento Python em Engenharia de Dados

Referência prática para pessoas desenvolvedoras e agentes de IA que criam, alteram, revisam ou testam código neste projeto (`f1`).

> Decisões marcadas com **[confirmar]** não estão definidas neste documento. A equipe deve confirmá-las e documentá-las antes de tratá-las como regra.

## Decisões obrigatórias do projeto

| Tema | Decisão |
| --- | --- |
| Dependências e ambiente virtual | Poetry (único gerenciador permitido) |
| Código da aplicação | `src/f1/` |
| Execução de ferramentas | `poetry run ...` |
| Arquitetura | Modular, responsabilidades bem definidas, baixo acoplamento |
| Lint, formatação e imports | Ruff |
| Testes unitários | pytest, cobertura mínima de **50%** |
| Documentação | MkDocs Material |

---

## 1. Princípios gerais

- **Legibilidade primeiro:** nomes descritivos, funções curtas, fluxo de controle simples.
- **Simplicidade:** resolva o problema atual. Evite abstrações prematuras e generalizações sem uso real.
- **Consistência:** siga os padrões já existentes no código e as regras do Ruff.
- **Tipagem quando útil:** anote assinaturas públicas e estruturas de dados com type hints.
- **Responsabilidade única:** cada função, classe e módulo faz uma coisa bem definida.
- **Evite:** duplicação, efeitos colaterais desnecessários (estado global, I/O escondido) e complexidade excessiva.
- **Segurança:** nunca inclua segredos, credenciais, tokens ou dados sensíveis no código, nos logs, nos testes, nos exemplos ou na documentação.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Piloto:
    id: int
    nome: str


def nomes_em_maiusculo(pilotos: list[Piloto]) -> list[str]:
    """Função pura: sem efeitos colaterais, fácil de testar."""
    return [p.nome.upper() for p in pilotos]
```

---

## 2. Estrutura do projeto

Estrutura recomendada (adapte os domínios ao projeto):

```text
f1/
├── pyproject.toml          # configuração do projeto, Poetry, Ruff, pytest
├── poetry.lock             # versionado
├── mkdocs.yml              # configuração da documentação
├── README.md
├── src/
│   └── f1/
│       ├── __init__.py
│       ├── config/         # leitura e validação de configuração
│       ├── ingestao/       # extração de fontes (APIs, arquivos, bancos)
│       ├── transformacao/  # regras de negócio e transformações puras
│       ├── carga/          # escrita em destinos (bancos, storage)
│       ├── modelos/        # schemas e tipos de dados
│       └── infra/          # clientes e adaptadores de sistemas externos
├── tests/
│   ├── __init__.py
│   ├── ingestao/           # espelha a estrutura de src/f1/
│   └── transformacao/
└── docs/
    ├── index.md
    └── ...
```

Regras:

- **Organize por domínio ou responsabilidade**, não por tipo técnico genérico.
- **Evite módulos genéricos** como `utils.py`, `helpers.py`, `common.py`, `misc.py`. Dê um nome que diga o que o módulo faz.
- **Evite arquivos grandes.** Se um módulo acumula várias responsabilidades ou ultrapassa o que cabe em uma leitura confortável, divida-o.
- **Separe camadas:** código de produção em `src/f1/`, testes em `tests/`, configurações na raiz (`pyproject.toml`, `mkdocs.yml`) e documentação em `docs/`.
- **Baixo acoplamento:** módulos de domínio não devem depender de detalhes de infraestrutura; injete dependências (clientes, conexões) por parâmetro.
- Os testes espelham a estrutura de `src/f1/`.

---

## 3. Poetry e dependências

O **Poetry é a única ferramenta permitida** para gerenciar dependências e o ambiente virtual.

### Comandos

```bash
# Instalar dependências do projeto
poetry install

# Executar qualquer comando no ambiente do projeto
poetry run python -m f1
poetry run pytest

# Adicionar dependência de produção
poetry add <pacote>

# Adicionar dependência de desenvolvimento (confirme o grupo no pyproject.toml)
poetry add --group dev <pacote>

# Remover dependência
poetry remove <pacote>

# Atualizar o lock sem alterar versões declaradas
poetry lock

# Ver dependências instaladas
poetry show
```

### Regras

- **Proibido:** `pip install`, `pip uninstall`, `pip freeze`, `requirements.txt` mantido manualmente e qualquer gerenciamento de dependências fora do Poetry.
- Mantenha o `poetry.lock` **atualizado e versionado** no repositório. Todo `poetry add`/`remove` deve ser commitado junto com o lock.
- Separe dependências de produção das de desenvolvimento (testes, lint, documentação) usando grupos.
- Adicione apenas dependências realmente necessárias e justifique as novas no pull request.
- Se o comando de grupos depender da versão do Poetry em uso, alinhe-o ao `pyproject.toml` e à documentação do Poetry. **[confirmar]**

---

## 4. Qualidade e estilo com Ruff

O Ruff cobre **lint, formatação e organização de imports**. Configure-o no `pyproject.toml`.

```toml
[tool.ruff]
line-length = 88
src = ["src", "tests"]

[tool.ruff.lint]
# Conjunto inicial sugerido; a equipe deve confirmar as regras finais. [confirmar]
select = ["E", "F", "I", "B", "UP", "SIM"]

[tool.ruff.format]
quote-style = "double"
```

### Comandos

```bash
# Verificar lint
poetry run ruff check .

# Corrigir problemas automaticamente corrigíveis (inclui ordenação de imports)
poetry run ruff check . --fix

# Organizar apenas imports
poetry run ruff check . --select I --fix

# Formatar o código
poetry run ruff format .

# Verificar formatação sem alterar arquivos (útil em CI)
poetry run ruff format . --check
```

### Regras

- Execute lint e formatação **antes de abrir um pull request**.
- O código deve seguir as regras configuradas no projeto.
- **Evite ignorar regras** (`# noqa`, `per-file-ignores`). Quando for inevitável, ignore a regra específica, no menor escopo possível, e adicione uma justificativa em comentário.

---

## 5. Testes com pytest

### Diretrizes

- Escreva **testes unitários** para a lógica de negócio e transformações.
- Cubra **casos de sucesso, de erro e limites relevantes** (listas vazias, valores nulos, tipos inesperados, extremos).
- Testes devem ser **independentes entre si** e **não depender de serviços externos** (rede, bancos, APIs, armazenamento) sempre que possível.
- Nomeie testes pelo comportamento: `test_<o_que>_<condicao>_<resultado>`.
- Use `pytest.mark.parametrize` para variar entradas sem duplicar código.
- Use **mocks ou fakes** quando apropriado para isolar efeitos externos, mas não substitua testes úteis por excesso de mocks. Prefira fakes simples e funções puras testadas diretamente.

```python
import pytest

from f1.transformacao.tempos import converter_para_segundos


@pytest.mark.parametrize(
    ("entrada", "esperado"),
    [("1:30.500", 90.5), ("0:59.000", 59.0)],
)
def test_converter_para_segundos_sucesso(entrada: str, esperado: float) -> None:
    assert converter_para_segundos(entrada) == esperado


def test_converter_para_segundos_formato_invalido() -> None:
    with pytest.raises(ValueError):
        converter_para_segundos("abc")
```

### Configuração e comandos

Configuração sugerida no `pyproject.toml` (alinhe ao projeto; requer `pytest-cov` como dependência de desenvolvimento, adicionada via `poetry add --group dev pytest pytest-cov`):

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "--cov=f1 --cov-report=term-missing --cov-fail-under=50"
```

```bash
# Executar os testes
poetry run pytest

# Relatório de cobertura no terminal
poetry run pytest --cov=f1 --cov-report=term-missing

# Relatório HTML
poetry run pytest --cov=f1 --cov-report=html
```

### Cobertura mínima

- A cobertura mínima exigida é de **50%**.
- Novas alterações **não devem reduzir a cobertura abaixo desse limite**.
- Cobertura é piso, não meta: priorize testar a lógica crítica, não apenas elevar o número.

---

## 6. Boas práticas de engenharia de dados

### Pipelines e transformações

- Prefira pipelines **previsíveis** e, quando aplicável, **idempotentes**: reexecutar com a mesma entrada produz o mesmo resultado, sem duplicar dados.
- Separe **extração, transformação e carga** em funções/módulos distintos.
- Mantenha transformações como **funções puras** sempre que possível.

### Validação nas fronteiras

- Valide **esquema, tipos, campos obrigatórios e dados inválidos** na entrada e na saída do sistema (APIs, arquivos, bancos).
- Defina o comportamento para registros inválidos (rejeitar, quarentena, registrar) e documente-o. **[confirmar]**
- Biblioteca de validação (por exemplo, Pydantic, Pandera): **[confirmar]** antes de adotar.

### Erros, logs e observabilidade

- Trate erros **explicitamente**; não use `except:` genérico nem silencie exceções.
- Use o módulo `logging` com mensagens úteis (contexto, identificadores de execução, contagens), não `print`.
- **Nunca registre segredos** nem dados pessoais desnecessários. Mascare ou omita campos sensíveis.

```python
import logging

logger = logging.getLogger(__name__)


def carregar(registros: list[dict]) -> int:
    logger.info("Iniciando carga", extra={"total": len(registros)})
    ...
```

### Volume e desempenho

- Evite carregar conjuntos de dados inteiros em memória sem necessidade: use **iteradores, geradores, leitura em lotes (chunks) ou streaming**.
- Considere **volume, particionamento e desempenho** desde o desenho.
- Meça antes de otimizar.

### Configuração e credenciais

- **Separe configuração de código.** Parâmetros variam por ambiente e vêm de variáveis de ambiente ou arquivos de configuração.
- **Credenciais ficam fora do repositório.** Se usar arquivos `.env`, inclua-os no `.gitignore` e versione apenas um modelo sem valores (por exemplo, `.env.example`).
- Mecanismo de gestão de segredos usado pela equipe: **[confirmar]**.

### Isolamento de efeitos externos

- Isole leitura e escrita em bancos, APIs e armazenamento em módulos/funções dedicados (adaptadores).
- Injete esses componentes nas funções de negócio para permitir fakes nos testes.

```python
from typing import Protocol


class RepositorioPilotos(Protocol):
    def listar(self) -> list[dict]: ...


def contar_pilotos(repo: RepositorioPilotos) -> int:
    return len(repo.listar())  # testável com um fake em memória
```

---

## 7. Documentação com MkDocs Material

### Organização

```text
docs/
├── index.md            # visão geral
├── instalacao.md       # instalação e configuração
├── execucao.md         # como executar
├── arquitetura.md      # módulos, fluxos e dependências
├── decisoes.md         # decisões relevantes e justificativas
└── exemplos.md         # exemplos de uso
```

`mkdocs.yml`:

```yaml
site_name: f1
theme:
  name: material
nav:
  - Início: index.md
  - Instalação: instalacao.md
  - Execução: execucao.md
  - Arquitetura: arquitetura.md
  - Decisões: decisoes.md
  - Exemplos: exemplos.md
```

### Comandos

```bash
# Adicionar dependências de documentação
poetry add --group docs mkdocs-material

# Servir a documentação localmente
poetry run mkdocs serve

# Gerar o site estático
poetry run mkdocs build
```

### Regras

- Documente **instalação, configuração, execução, arquitetura, decisões relevantes e exemplos de uso**.
- **Atualize a documentação junto com** alterações de comportamento ou de interface pública.
- Não inclua segredos nem dados sensíveis em exemplos.
- A publicação do site (onde e como) deve ser definida pela equipe. **[confirmar]**

---

## 8. Fluxo de trabalho e revisão

### Checklist antes de abrir um pull request

- [ ] Dependências alteradas apenas via Poetry e `poetry.lock` atualizado.
- [ ] `poetry run ruff check .` sem erros.
- [ ] `poetry run ruff format . --check` sem diferenças.
- [ ] `poetry run pytest` passando.
- [ ] Cobertura **≥ 50%** e sem queda abaixo do limite.
- [ ] Novos comportamentos e casos de erro com testes.
- [ ] Documentação atualizada (e `poetry run mkdocs build` sem erros, quando houver mudança de docs).
- [ ] Nenhum segredo, credencial ou dado sensível no código, logs, testes ou docs.
- [ ] Nenhum arquivo gerado no commit (`.venv`, `__pycache__`, `htmlcov`, `.coverage`, `site/`, dados locais).

### Boas práticas de revisão

- Mantenha **mudanças pequenas e focadas**; separe refatorações de mudanças de comportamento.
- Descreva o objetivo e o impacto no pull request (dados, interfaces, desempenho).
- Revise impactos em consumidores, esquemas e reprocessamentos.
- Quem revisa verifica: clareza, responsabilidades, acoplamento, testes, tratamento de erros e ausência de segredos.
