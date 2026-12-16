# Intelligent Job Scheduler

Projeto complementar de aplicação prática — COM100, Pensamento Computacional,
Bacharelado em Ciência de Dados da Universidade Virtual do Estado de São Paulo
(UNIVESP).

Simulador de escalonamento não preemptivo de tarefas computacionais, utilizando
Python, SimPy, Streamlit e Plotly. A aplicação compara políticas clássicas e
recomenda a melhor alternativa observada conforme um objetivo operacional.

O termo *intelligent* refere-se ao mecanismo de recomendação baseado em
regras e indicadores comparativos. O projeto não utiliza aprendizado de
máquinas nem um modelo generativo.

## 1. Problema e objetivo

Em operações de dados, tarefas competem por capacidade computacional.
A ordem de execução pode influenciar os tempos de espera, o cumprimento
de prazos operacionais e a duração da janela de processamento.

O objetivo é demonstrar como a disciplina de Pensamento Computacional,
especialmente planejamento de tarefas, Shortest Processing Time (SPT)
e pesquisa operacional, pode fundamentar a análise de alternativas de
escalonamento.

A simulação utiliza cargas fictícias. Nenhum job real é consultado,
modificado ou executado.

## 2. Políticas implementadas

| Política | Estratégia |
|---|---|
| FCFS — First Come, First Served | Seleciona a tarefa de chegada mais antiga |
| SPT — Shortest Processing Time | Seleciona a tarefa disponível com menor duração estimada |
| PRIORITY | Seleciona a maior prioridade operacional (1 é mais alta; 5, mais baixa) |
| EDD — Earliest Due Date | Seleciona o prazo de conclusão absoluto mais próximo; tarefas sem prazo ficam por último |
| LPT — Longest Processing Time | Seleciona a tarefa disponível com maior duração estimada |

Os desempates utilizam o minuto de chegada e, em seguida, o identificador
da tarefa em ordem lexicográfica. Quando vários workers estão livres, o
menor identificador de worker é selecionado primeiro.

## 3. Arquitetura

```mermaid
flowchart TD
    A[Carga de trabalho JSON] --> B[Validação e modelos]
    B --> C[Simulação por eventos com SimPy]
    C --> D[FCFS, SPT, PRIORITY, EDD, LPT]
    D --> E[Indicadores de execução]
    E --> F[Recomendação por objetivo]
    E --> G[Dashboard e cronograma Gantt]
    F --> G
    G --> H[Relatórios JSON e CSV]
```

| Componente | Responsabilidade |
|---|---|
| models.py | Modelos imutáveis e validação de metadados |
| engine.py | Motor de simulação e fila de escalonamento |
| metrics.py | Indicadores e recomendação por objetivo |
| report.py | Exportação de dados CSV e JSON |
| visualization.py | Comparação de políticas e cronograma Gantt |
| __main__.py | Interface de linha de comando |
| app.py | Dashboard interativo Streamlit |
| tests/ | Testes unitários e de integração |

A separação preserva a independência entre lógica da simulação, medição,
visualização e interface. A simulação também pode ser utilizada sem
iniciar o Streamlit.

## 4. Estrutura do repositório

```text
intelligent-job-scheduler/
├── README.md
├── app.py
├── intelligent_scheduler/
│   ├── __init__.py
│   ├── __main__.py
│   ├── models.py
│   ├── engine.py
│   ├── metrics.py
│   ├── report.py
│   └── visualization.py
├── data/
│   ├── sample_jobs.json
│   └── batch_jobs.json
├── examples/
│   ├── commercial/
│   │   ├── summary.json
│   │   ├── comparison.csv
│   │   ├── schedule_fcfs.csv
│   │   ├── schedule_spt.csv
│   │   ├── schedule_priority.csv
│   │   ├── schedule_edd.csv
│   │   ├── schedule_lpt.csv
│   │   └── visualization.html
│   └── batch/
│       ├── summary.json
│       ├── comparison.csv
│       └── schedule_*.csv
├── tests/
│   ├── test_models.py
│   ├── test_engine.py
│   ├── test_metrics.py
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

## 5. Instalação e execução

Utilize Python 3.12 ou superior. O projeto foi testado em Python 3.12.16.
As dependências diretas estão fixadas nas versões utilizadas no teste.

### Windows — PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Se a ativação do ambiente estiver bloqueada por política local, execute
o interpretador diretamente, sem alterar a política do computador:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

### Linux ou macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Abra o endereço exibido no terminal, normalmente
[http://localhost:8501](http://localhost:8501).

### Utilização do painel

1. Selecione um dos exemplos ou importe uma carga de trabalho JSON.
2. Configure de 1 a 16 workers simultâneos na interface.
3. Escolha o objetivo de otimização.
4. Consulte a política recomendada e selecione a agenda a detalhar.
5. Analise o Gantt por worker e os indicadores comparativos.
6. Exporte a agenda, a comparação e o resumo.

A visualização de referência está disponível no arquivo
[visualization.html](examples/commercial/visualization.html). Abra-o
localmente após extrair o projeto. O HTML contém os recursos do Plotly
e não necessita de internet para carregar os gráficos.

## 6. Formato dos dados

```json
{
  "workload": "Exemplo de processamento",
  "jobs": [
    {
      "id": "job_a",
      "name": "Ingestão",
      "arrival_minute": 0,
      "duration_minutes": 20,
      "priority": 2,
      "deadline_minute": 40
    },
    {
      "id": "job_b",
      "name": "Validação",
      "arrival_minute": 5,
      "duration_minutes": 8,
      "priority": 1,
      "deadline_minute": 20
    }
  ]
}
```

| Campo | Tipo | Regra |
|---|---|---|
| workload | string | Nome não vazio, até 120 caracteres |
| jobs | array | De 1 a 250 tarefas |
| id | string | Único, de 1 a 48 caracteres; letras, números, ponto, sublinhado e hífen, iniciando por letra ou número |
| name | string | Nome não vazio, até 120 caracteres |
| arrival_minute | inteiro | Minuto absoluto da chegada, de 0 a 100.000 |
| duration_minutes | inteiro | Tempo de processamento, de 1 a 10.080 minutos |
| priority | inteiro | De 1 a 5; opcional, padrão 3 |
| deadline_minute | inteiro ou null | Minuto absoluto de conclusão; opcional, não inferior à chegada e até 1.000.000 |

O arquivo deve estar codificado em UTF-8 e possuir até 1 MB.
Um prazo impossível de cumprir ainda pode ser informado: a simulação
registrará a perda do prazo corretamente.

O cenário não contém dependências entre tarefas. Os nomes dos exemplos
são ilustrativos, e uma chegada representa a disponibilidade da tarefa
para processamento, não a execução de um predecessor.

## 7. Metodologia de simulação

O SimPy controla o relógio virtual. O motor não espera em tempo real:
avança diretamente ao próximo evento relevante (chegada ou conclusão).

A cada evento:

1. libere os workers que concluíram suas tarefas;
2. admita todas as tarefas que chegaram naquele instante;
3. ordene a fila de prontos pela política selecionada;
4. distribua tarefas aos workers livres;
5. avance ao próximo evento.

A implementação utiliza heaps (filas de prioridade) para as tarefas
prontas, os workers livres e os tempos de conclusão.

Todos os workers são homogêneos. Uma tarefa ocupa exatamente um worker
até concluir: não há preempção, migração ou divisão de um job entre
workers. A fila é work-conserving: sempre que existir tarefa disponível
e worker livre, inicia uma execução.

As cinco políticas são avaliadas com a mesma carga de trabalho, a mesma
capacidade e os mesmos parâmetros. O experimento é determinístico.

## 8. Indicadores

| Indicador | Definição |
|---|---|
| Waiting time | Início − chegada (min) |
| Turnaround time | Término − chegada (min) |
| Makespan | Último término − primeira chegada (min); inclui ociosidade interna |
| Espera média | Média dos tempos de espera |
| Espera máxima | Maior tempo de espera observado |
| Utilização | Soma das durações / (workers × makespan) × 100 |
| Throughput | Total de tarefas × 60 / makespan, em jobs/h |
| Cumprimento de SLA | Tarefas com prazo cumprido / tarefas com prazo definido × 100 |
| Atraso | max(0, término − prazo), para tarefas com prazo |
| Atraso médio | Média do atraso das tarefas com prazo definido, incluindo zeros |

O indicador SLA é uma aproximação educacional de cumprimento de prazos.
Tarefas sem prazo não integram seu denominador. Se nenhuma tarefa tiver
prazo definido, o SLA é indeterminado e apresentado como N/A.

Um job que termina no instante exato de seu prazo é considerado cumprido.

## 9. Recomendação por objetivo

| Objetivo selecionado | Critério principal | Desempates |
|---|---|---|
| Minimizar espera média | Menor espera média | Espera máxima, makespan |
| Cumprir prazos | Menor número de prazos perdidos | Atraso médio, espera média |
| Minimizar duração total | Menor makespan | Espera média |
| Reduzir pior espera | Menor espera máxima | Espera média |

O desempate final é pelo nome da política. Na ausência de prazos,
o objetivo SLA utiliza espera média como alternativa e informa
explicitamente a alteração. A comparação avalia as cinco heurísticas, sem
afirmar que o resultado é ótimo entre todos os escalonamentos possíveis.

Minimizar a espera máxima é um indicador de justiça operacional,
não uma medida completa de equidade.

## 10. Resultados reais do simulador

### 10.1. Janela comercial — dois workers

A carga fictícia possui 12 jobs, dos quais 10 têm prazo definido, com
durações e chegadas diferentes.

| Política | Espera média (min) | Makespan (min) | Utilização | SLA |
|---|---:|---:|---:|---:|
| FCFS | 45,50 | 119 | 98,32% | 30% |
| SPT | 18,75 | 128 | 91,41% | 80% |
| PRIORITY | 25,75 | 140 | 83,57% | 100% |
| EDD | 24,00 | 134 | 87,31% | 100% |
| LPT | 61,67 | 117 | 100% | 20% |

**Interpretação:**

- SPT apresentou a menor espera média observada, cerca de 58,8%
  inferior ao FCFS neste cenário.
- EDD e PRIORITY cumpriram todos os dez prazos definidos. EDD venceu
  no desempate porque apresentou menor espera média.
- LPT obteve o menor makespan observado, mas perdeu oito dos dez
  prazos. A utilização de 100% não significa, isoladamente, melhor
  qualidade operacional.

Logo, o objetivo de negócio altera a escolha recomendada.

Resultados completos, gerados pela execução do código:

- [Resumo e recomendação JSON](examples/commercial/summary.json)
- [Comparação CSV](examples/commercial/comparison.csv)
- [Agenda EDD](examples/commercial/schedule_edd.csv)
- [Gráficos interativos](examples/commercial/visualization.html)

### 10.2. Lote simultâneo — um worker

Cinco tarefas chegam no mesmo instante, sem prazo definido.

| Política | Espera média (min) | Makespan (min) |
|---|---:|---:|
| FCFS | 36,60 | 65 |
| SPT | 11,80 | 65 |
| PRIORITY | 25,20 | 65 |
| EDD | 36,60 | 65 |
| LPT | 40,20 | 65 |

O segundo cenário evidencia que o makespan pode ser igual para todas
as ordens em um único worker, enquanto a espera individual muda de
maneira importante.

- [Comparação do lote CSV](examples/batch/comparison.csv)
- [Resumo do lote JSON](examples/batch/summary.json)

## 11. Interface de linha de comando

A análise também pode ser executada sem o dashboard:

```bash
python -m intelligent_scheduler data/sample_jobs.json --workers 2 --goal sla --output reports
```

Parâmetros disponíveis:

- `--workers`: de 1 a 32 workers;
- `--goal`: waiting, sla, makespan ou fairness;
- `--output`: diretório dos relatórios.

O relatório registra a recomendação, os indicadores agregados e uma
agenda CSV para cada política. Os exemplos incluídos foram produzidos
com a CLI.

## 12. Qualidade de código e testes

```bash
python -m pip install -r requirements-dev.txt
python -m ruff check .
python -m ruff format --check .
python -m pytest -q
```

As práticas adotadas incluem:

- PEP 8 e docstrings conforme PEP 257;
- type hints nas interfaces principais;
- nomenclatura técnica em inglês e comentários em português;
- validação dos modelos e tratamento de entradas inválidas;
- separação de responsabilidades;
- resultados determinísticos e testes automatizados;
- configuração de integração contínua com GitHub Actions.

Os testes verificam o contrato JSON, ordens esperadas das cinco políticas,
ausência de sobreposição entre tarefas no mesmo worker, chegadas
simultâneas a conclusões, não preempção, desempates, utilização, prazos,
recomendação, exportação, cronogramas e mudanças de parâmetros no
Streamlit usando AppTest.

Na execução de referência, 63 testes passaram e o Ruff aprovou o código.
O ambiente apresentou uma advertência de depreciação em um plugin
externo do Pytest, sem impacto nos testes. A interface foi exercitada
por AppTest; sua renderização visual completa em navegador não foi
validada. O workflow de integração contínua foi configurado, mas ainda
não foi executado no GitHub.

## 13. Limitações e evolução

- Durações são conhecidas e fixas. Não há distribuição aleatória,
  incerteza, retry ou falha de infraestrutura.
- Workers são homogêneos, sem custos distintos, preempção ou recursos
  compartilhados adicionais.
- A carga é independente; dependências em DAG são tema do projeto
  Data Pipeline Dependency Analyzer e não foram integradas aqui.
- A simulação é não preemptiva e não planeja ociosidade deliberada para
  antecipar chegadas futuras.
- A recomendação considera apenas as cinco heurísticas implementadas.
- Não há integração com PowerCenter, Databricks, Airflow ou outro
  orquestrador, nem execução de jobs ou alterações em produção.
- Cargas muito densas podem exigir zoom no cronograma.

Possíveis extensões: integração com o grafo de dependências, estimativa
de durações com histórico, recursos heterogêneos, prioridades com
envelhecimento, restrições de concorrência e análise de custos.

Essas possibilidades são propostas para evolução, não funcionalidades
já implementadas.

## 14. Referências

- [UNIVESP — Plano de Ensino COM100](https://assets.univesp.br/blackboard/plano-de-ensino/disciplinas/COM100.html)
- [PEP 8 — Style Guide for Python Code](https://peps.python.org/pep-0008/)
- [PEP 257 — Docstring Conventions](https://peps.python.org/pep-0257/)
- [SimPy](https://simpy.readthedocs.io/)
- [Streamlit](https://streamlit.io/)
- [Plotly](https://plotly.com/python/)
- [Pytest](https://docs.pytest.org/)

## 15. Sobre o mantenedor e créditos

**Ricardo Oliveira Junqueira Leite**

Bacharel em Ciência de Dados pela Universidade Virtual do Estado de São Paulo
(UNIVESP).

[LinkedIn](https://www.linkedin.com/in/ricardo-oliveira-junqueira-leite/)

Este projeto é uma iniciativa complementar de portfólio acadêmico e
profissional, sem vínculo institucional oficial com a UNIVESP e sem
representar sistemas de empregadores. O código foi elaborado com apoio
de inteligência artificial e deve ser estudado, revisado e validado pelo
mantenedor antes da publicação.

Os materiais didáticos institucionais pertencem à UNIVESP e aos
respectivos autores. O projeto não redistribui esses materiais nem
utiliza dados corporativos.
