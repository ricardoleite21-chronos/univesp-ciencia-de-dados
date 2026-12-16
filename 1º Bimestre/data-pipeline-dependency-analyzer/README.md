# Data Pipeline Dependency Analyzer

Projeto complementar de aplicação prática — COM100, Pensamento Computacional,
Bacharelado em Ciência de Dados da Universidade Virtual do Estado de São Paulo
(UNIVESP).

Aplicação local para modelar pipelines como grafos dirigidos, identificar
dependências e simular impactos operacionais utilizando Python, NetworkX,
Streamlit e Plotly.

## 1. Problema e objetivo

Pipelines de dados geralmente possuem tarefas interdependentes. Em caso de
falha em uma delas, a identificação manual dos processos potencialmente
afetados pode dificultar o diagnóstico, a comunicação e o planejamento de
recuperação.

O projeto demonstra como a teoria dos grafos pode representar essas relações,
permitindo analisar predecessores, dependentes e sequências lógicas de execução.

O simulador não consulta nem executa jobs reais. Os metadados de exemplo são
integralmente fictícios e não contêm informações de ambientes corporativos.

## 2. Funcionalidades

- Importação e validação de metadados em JSON.
- Construção de grafos dirigidos: predecessor → tarefa dependente.
- Visualização interativa das tarefas e suas dependências.
- Identificação de predecessores e sucessores diretos e transitivos.
- Simulação de falhas e avaliação de impacto a jusante.
- Detecção de dependências circulares, incluindo autoenlaces.
- Bloqueio de planejamento quando o grafo contém ciclos.
- Ordenação topológica e agrupamento em níveis de execução.
- Cálculo de um caminho crítico ponderado pela duração das tarefas.
- Sequência lógica de reprocessamento das tarefas potencialmente afetadas.
- Identificação de predecessores externos ao plano de recuperação.
- Exportação de relatórios em JSON e CSV.
- Interface de linha de comando para análise sem o dashboard.

## 3. Arquitetura

```mermaid
flowchart LR
    A[Metadados JSON] --> B[Validação]
    B --> C[NetworkX: DiGraph]
    C --> D{Existe ciclo?}
    D -->|Sim| E[Diagnóstico e bloqueio]
    D -->|Não| F[Análise de impacto]
    D -->|Não| G[Caminho crítico e níveis]
    F --> H[Plano de recuperação]
    G --> I[Dashboard e relatórios]
    H --> I
```

| Componente | Responsabilidade |
|---|---|
| models.py | Modelos e validação dos metadados |
| analysis.py | Construção do grafo, impacto, ciclos e planejamento |
| report.py | Exportação de relatórios |
| visualization.py | Visualização direcionada com Plotly |
| __main__.py | Interface de linha de comando |
| app.py | Dashboard interativo em Streamlit |
| tests/ | Testes de lógica, integração, CLI e interface |

A separação entre processamento, visualização e interface facilita testes,
manutenção e extensão do projeto.

## 4. Estrutura do repositório

```text
data-pipeline-dependency-analyzer/
├── README.md
├── app.py
├── pipeline_analyzer/
│   ├── __init__.py
│   ├── __main__.py
│   ├── models.py
│   ├── analysis.py
│   ├── report.py
│   └── visualization.py
├── data/
│   ├── sample_pipeline.json
│   └── cyclic_pipeline.json
├── examples/
│   ├── valid/
│   │   ├── analysis.json
│   │   ├── impact.csv
│   │   └── dependency_graph.html
│   └── cyclic/
│       └── cycle_diagnostic.json
├── tests/
│   ├── test_models.py
│   ├── test_analysis.py
│   ├── test_report.py
│   ├── test_cli.py
│   └── test_app.py
├── .github/workflows/quality.yml
├── .streamlit/config.toml
├── .gitignore
├── pyproject.toml
├── requirements.txt
└── requirements-dev.txt
```

## 5. Instalação

Utilize Python 3.12 ou superior. A versão testada foi Python 3.12.16.
As versões das dependências diretas estão fixadas nos arquivos de requisitos.

Execute os comandos na raiz do diretório extraído.

### Windows — PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Se a ativação de scripts estiver bloqueada por uma política local, use o
interpretador diretamente, sem alterar a política:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

### Linux ou macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## 6. Executar a aplicação

```bash
python -m streamlit run app.py
```

Acesse o endereço local exibido no terminal, normalmente
[http://localhost:8501](http://localhost:8501).

1. Selecione o pipeline de exemplo ou importe um JSON próprio.
2. Escolha a tarefa cuja falha deseja simular.
3. Consulte o grafo e os indicadores de impacto.
4. Navegue pelas abas Impacto, Recuperação, Caminho crítico e Inventário.
5. Exporte a análise em JSON ou CSV.

A visualização de referência também está disponível em
[dependency_graph.html](examples/valid/dependency_graph.html). Abra o
arquivo localmente após extrair o projeto; ele contém os recursos do Plotly
para visualização offline.

A aplicação não necessita de credenciais de bancos, Databricks ou PowerCenter.
Execute localmente; não publique metadados, tokens ou dados proprietários.

## 7. Formato dos metadados

O arquivo deve conter o nome do pipeline e uma lista de tarefas. A direção
da dependência é definida pela lista `dependencies`: cada ID listado
representa uma tarefa que deve anteceder a tarefa atual.

```json
{
  "pipeline": "Pipeline de demonstração",
  "tasks": [
    {
      "id": "extract",
      "name": "Extrair dados",
      "owner": "Engenharia de Dados",
      "duration_minutes": 10,
      "dependencies": []
    },
    {
      "id": "transform",
      "name": "Transformar dados",
      "owner": "Engenharia de Dados",
      "duration_minutes": 20,
      "dependencies": ["extract"]
    }
  ]
}
```

| Campo | Tipo | Regra |
|---|---|---|
| pipeline | string | Nome obrigatório, até 120 caracteres |
| tasks | array | De 1 a 150 tarefas |
| id | string | Único, com 1 a 48 caracteres alfanuméricos, ponto, hífen ou sublinhado; inicia por letra ou número |
| name | string | Nome obrigatório, até 120 caracteres |
| owner | string | Equipe ou responsável; opcional, até 120 caracteres |
| duration_minutes | number | Número finito entre 0 e 10080, inclusive |
| dependencies | array | IDs existentes, sem duplicatas |

O arquivo deve estar em UTF-8, com até 1 MB e até 1.000 dependências.
O aplicativo rejeita referências inexistentes. Ciclos válidos
sintaticamente são preservados para produzir um diagnóstico, mas não são
considerados pipelines executáveis.

## 8. Algoritmos e metodologia

### 8.1. Modelagem de dependências

Cada tarefa é um nó. Cada relação de dependência é uma aresta dirigida
que aponta do predecessor para seu dependente. Com isso, podemos utilizar
as operações do NetworkX para explorar o grafo.

### 8.2. Análise de impacto

- **Predecessores diretos:** tarefas imediatamente anteriores.
- **Upstream:** todos os ancestrais da tarefa selecionada.
- **Sucessores diretos:** dependentes imediatos.
- **Downstream:** todos os descendentes da tarefa selecionada.
- **Não afetadas na simulação:** tarefas que não estão na falha nem a jusante.
  Esse conjunto pode incluir os predecessores.

O percentual mostrado no painel é:

```text
Impacto (%) = quantidade de descendentes / total de tarefas × 100
```

A tarefa selecionada não faz parte do numerador, mas é incluída no plano
de recuperação sugerido. Todos os impactos são potenciais, não incidentes
observados.

### 8.3. Detecção de ciclos

A detecção utiliza a operação `networkx.find_cycle` para identificar
um ciclo testemunha. Se existir qualquer ciclo no grafo, o planejamento
topológico é bloqueado até a correção dos metadados.

### 8.4. Ordenação topológica

A ordenação organiza os nós de um DAG de acordo com suas dependências.
A função `topological_generations` identifica níveis nos quais as tarefas
podem, em princípio, ser processadas em paralelo, desde que haja recursos
suficientes e as dependências anteriores tenham sido satisfeitas.

Os níveis são agrupamentos lógicos, não um cronograma otimizado.

### 8.5. Caminho crítico

A duração é atribuída aos nós, e não às arestas. A implementação utiliza
programação dinâmica sobre a ordenação topológica.

```text
Término(nó) = Duração(nó) + maior Término(predecessor)
```

Quando não existem predecessores, o início é zero. O maior término de
um nó terminal fornece a duração mínima teórica do pipeline, considerando
o modelo de dependências e paralelismo ilimitado. A trilha de predecessores
reconstrói um caminho de duração máxima.

Se houver empate entre caminhos críticos, uma das alternativas é escolhida
de maneira determinística. O cálculo não considera filas, horários,
calendários, limites de cluster ou durações variáveis.

### 8.6. Plano lógico de recuperação

A função de recuperação cria um subgrafo contendo a tarefa selecionada e
todos os seus descendentes, ordenando-os em níveis topológicos.

Predecessores imediatos das tarefas do subgrafo que estão fora dele são
identificados como pré-requisitos externos a validar.

O plano não executa reparos. Antes de reprocessar em um ambiente real,
é necessário corrigir a causa, confirmar autorização, verificar resultados
dos predecessores, idempotência, dependências condicionais, qualidade dos
dados, estado das execuções e possíveis efeitos colaterais.

## 9. Cenário de referência

O exemplo representa um Lakehouse comercial fictício com 12 tarefas e
11 dependências.

Ao simular a falha em `dim_customers`, o projeto calculou:

| Indicador | Resultado |
|---|---:|
| Total de tarefas | 12 |
| Dependências dirigidas | 11 |
| Predecessores transitivos | 2 |
| Descendentes potencialmente afetados | 5 |
| Impacto a jusante | 41,67% |
| Tarefas no plano de recuperação | 6 |
| Lotes lógicos de recuperação | 4 |
| Duração mínima teórica do pipeline | 87 minutos |

### Caminho crítico calculado

```mermaid
flowchart LR
    A[Extrair clientes: 12 min] --> B[Validar clientes: 8 min]
    B --> C[Dimensão clientes: 15 min]
    C --> D[Fato pedidos: 25 min]
    D --> E[Atributos clientes: 18 min]
    E --> F[Publicar dataset ML: 9 min]
```

12 + 8 + 15 + 25 + 18 + 9 = **87 minutos**.

### Plano de recuperação

| Lote | Tarefas |
|---|---|
| 1 | dim_customers |
| 2 | fact_orders |
| 3 | customer_features, sales_metrics |
| 4 | dashboard, publish_ml_dataset |

Predecessores externos: **validate_customers** e **validate_orders**.

Os relatórios foram produzidos pela execução real do código:

- [Análise JSON](examples/valid/analysis.json)
- [Impacto CSV](examples/valid/impact.csv)
- [Diagnóstico de dependência circular](examples/cyclic/cycle_diagnostic.json)

## 10. Interface de linha de comando

Para gerar os relatórios sem abrir o Streamlit:

```bash
python -m pipeline_analyzer data/sample_pipeline.json --task dim_customers --output reports
```

Serão criados `reports/analysis.json` e `reports/impact.csv`.

Para validar um ciclo:

```bash
python -m pipeline_analyzer data/cyclic_pipeline.json --task task_a --output reports/cyclic
```

Será gerado `cycle_diagnostic.json` e o programa retornará código 2,
sem gerar um novo CSV. Utilize diretórios de saída distintos para evitar
confundir arquivos de execuções diferentes.

Códigos de saída: 0 para análise bem-sucedida, 1 para erro de entrada ou
arquivo e 2 para ciclo detectado (ou argumentos inválidos do argparse).

## 11. Testes e qualidade de código

```bash
python -m pip install -r requirements-dev.txt
python -m ruff check .
python -m ruff format --check .
python -m pytest -q
```

O projeto adota PEP 8, docstrings conforme a PEP 257, tipagem explícita
nas interfaces principais, nomes técnicos em inglês, documentação em
português e separação de responsabilidades.

Cobertura funcional dos testes:

- validação de metadados, limites, duplicatas e referências inexistentes;
- relações diretas e transitivas;
- caminho crítico, inclusive em componentes desconectados e duração zero;
- ordenação topológica e lotes de recuperação;
- bloqueio de ciclos e autoenlaces;
- exportação CSV/JSON e neutralização de fórmulas em campos textuais;
- representação de nós e arestas no gráfico Plotly;
- execução da CLI;
- mudança da tarefa simulada, diagnóstico de ciclos e estado de importação
  da interface Streamlit, utilizando AppTest.

Na execução de referência, os 36 testes passaram e o Ruff não apontou
erros. O servidor Streamlit iniciou localmente. Os testes do aplicativo
foram feitos com AppTest; a renderização visual completa em navegador
não foi validada porque o executável do navegador não estava disponível
no ambiente. Há uma advertência de depreciação num plugin externo do
Pytest, sem impacto na aprovação dos testes.

A configuração GitHub Actions fornece uma rotina de integração contínua
para executar lint e testes quando o código for publicado. O workflow
ainda não foi executado no GitHub.

## 12. Limitações e possibilidades de evolução

A aplicação utiliza um JSON normalizado e não possui integração nativa
com PowerCenter, Databricks, Airflow ou outros orquestradores. A análise
considera dependências obrigatórias, sem expressões condicionais, retries
automáticos, recursos limitados ou estados históricos.

Em grafos grandes ou muito conectados, os rótulos podem ficar densos.
Os limites de entrada mantêm a visualização adequada a demonstrações,
mas não substituem uma plataforma corporativa de observabilidade.

Possíveis extensões:

- adaptadores autorizados para metadados de orquestradores;
- análise de SLAs, SLOs e janelas operacionais;
- medição histórica das durações;
- caminho crítico com folgas por tarefa;
- filtros por equipe, domínio ou produto;
- suporte a múltiplas falhas simultâneas.

Essas extensões não fazem parte da implementação entregue.

## 13. Referências

- [UNIVESP — Plano de Ensino COM100](https://assets.univesp.br/blackboard/plano-de-ensino/disciplinas/COM100.html)
- [PEP 8 — Style Guide for Python Code](https://peps.python.org/pep-0008/)
- [PEP 257 — Docstring Conventions](https://peps.python.org/pep-0257/)
- [NetworkX](https://networkx.org/)
- [Streamlit](https://streamlit.io/)
- [Plotly](https://plotly.com/python/)
- [Pytest](https://docs.pytest.org/)

## 14. Sobre o mantenedor e créditos

**Ricardo Oliveira Junqueira Leite**

Bacharel em Ciência de Dados — Universidade Virtual do Estado de São Paulo
(UNIVESP).

[LinkedIn](https://www.linkedin.com/in/ricardo-oliveira-junqueira-leite/)

Este projeto é uma iniciativa complementar de portfólio acadêmico e
profissional. Não representa um projeto institucional da UNIVESP nem uma
solução oficial de qualquer empregador. O código foi elaborado com apoio
de inteligência artificial e deve ser estudado, revisado e validado pelo
mantenedor antes de sua publicação.

A disciplina e seus materiais institucionais são de responsabilidade
da UNIVESP e dos respectivos autores. O projeto não redistribui esses
materiais, tampouco utiliza dados corporativos.
