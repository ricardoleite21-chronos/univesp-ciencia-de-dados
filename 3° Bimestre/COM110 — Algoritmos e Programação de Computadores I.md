# COM110 — Algoritmos e Programação de Computadores I | UNIVESP

![Instituição](https://img.shields.io/badge/Instituição-UNIVESP-red)
![Carga Horária](https://img.shields.io/badge/Carga%20Horária-80h-blue)
![Área](https://img.shields.io/badge/Área-Ciência%20da%20Computação-green)
![Algorithms](https://img.shields.io/badge/Algorithms-Programming%20Fundamentals-orange)
![Python](https://img.shields.io/badge/Python-Programming-3776AB?logo=python&logoColor=white)

## 1. Informações acadêmicas

| Informação | Descrição |
| --- | --- |
| Instituição | Universidade Virtual do Estado de São Paulo — UNIVESP |
| Curso | Bacharelado em Ciência de Dados |
| Disciplina | Algoritmos e Programação de Computadores I |
| Código | COM110 |
| Carga horária | 80 horas |
| Modalidade | Educação a distância |
| Formação | Ciclo Básico |
| Linguagem de programação | Python |
| Pré-requisitos | Não possui |

## 2. Descrição da disciplina

A disciplina de Algoritmos e Programação de Computadores I
aborda os fundamentos da lógica de programação, da construção
de algoritmos e do desenvolvimento de soluções computacionais
utilizando a linguagem Python.

São estudados tipos de dados, variáveis, operadores, funções,
estruturas condicionais, estruturas de repetição, listas,
tuplas, vetores, matrizes e técnicas de depuração de programas.

A formação proporciona o desenvolvimento do raciocínio lógico,
da capacidade de resolução de problemas e da construção de
programas organizados, documentados e reutilizáveis.

Esses conhecimentos constituem uma base fundamental para
disciplinas e atividades relacionadas à Ciência de Dados,
Engenharia de Dados, Inteligência Artificial, Machine Learning
e Engenharia de Software.

## 3. Objetivos de aprendizagem

- Compreender os fundamentos da lógica de programação.
- Desenvolver algoritmos para resolução de problemas.
- Conhecer a sintaxe e as principais estruturas da linguagem Python.
- Manipular diferentes tipos e estruturas de dados.
- Utilizar operadores aritméticos, relacionais e lógicos.
- Implementar estruturas condicionais.
- Desenvolver estruturas de repetição.
- Criar funções reutilizáveis.
- Manipular vetores e matrizes.
- Implementar mecanismos de entrada e saída de dados.
- Identificar e corrigir erros de programação.
- Documentar programas.
- Compreender fundamentos de testes automatizados.

## 4. Conteúdo programático

| Semana | Tema | Principais conteúdos |
| --- | --- | --- |
| 01 | Introdução a Algoritmos e Python | Lógica, algoritmos, fluxogramas e ambiente de desenvolvimento |
| 02 | Tipos de Dados — Parte 1 | Variáveis, expressões, operadores e strings |
| 03 | Tipos de Dados — Parte 2 | Listas, tuplas, tipos de dados e biblioteca padrão |
| 04 | Criação de Programas | Funções, entrada e saída de dados, documentação |
| 05 | Estruturas de Condição | Condições simples, compostas e múltiplas |
| 06 | Estruturas de Repetição | Laços for, while, break, continue e pass |
| 07 | Vetores e Matrizes | Listas e estruturas multidimensionais |
| 08 | Depuração de Programas e Revisão | Identificação de erros, testes e consolidação |

## 5. Desenvolvimento semanal

### Semana 1 — Introdução a Algoritmos e Python

Introdução aos fundamentos da computação, da lógica de programação
e da representação de soluções computacionais.

**Principais conceitos:**

- Lógica de programação.
- Algoritmos.
- Pseudocódigo.
- Fluxogramas.
- Linguagens de programação.
- Introdução à linguagem Python.
- Ambientes de desenvolvimento.
- Execução de programas.
- Instruções sequenciais.
- Resolução de problemas computacionais.

**Exemplo prático:**

```python
"""Exemplo introdutório de programação em Python."""

message = "Olá, Ciência de Dados!"

print(message)
```

**Aplicações profissionais:**

- Automação de atividades.
- Desenvolvimento de scripts.
- Prototipagem de soluções.
- Construção de algoritmos.
- Automatização de processos analíticos.

[Notebook da Semana 1](./COM110-semana-1.ipynb)

### Semana 2 — Tipos de Dados: Parte 1

Estudo das representações básicas de informações e das operações
disponíveis na linguagem Python.

**Principais conceitos:**

- Variáveis.
- Constantes por convenção.
- Números inteiros.
- Números de ponto flutuante.
- Strings.
- Valores booleanos.
- Conversão entre tipos.
- Operadores aritméticos.
- Operadores relacionais.
- Operadores lógicos.
- Precedência de operadores.

**Exemplo prático:**

```python
"""Cálculo de uma taxa de sucesso operacional."""

total_executions = 100
successful_executions = 95

success_rate = successful_executions / total_executions * 100

print(f"Taxa de sucesso: {success_rate:.2f}%")
```

**Aplicações em Ciência de Dados:**

- Manipulação de variáveis quantitativas.
- Conversão de tipos de dados.
- Cálculo de indicadores.
- Transformação de informações.
- Validação de dados.

[Notebook da Semana 2](./COM110-semana-2.ipynb)

### Semana 3 — Tipos de Dados: Parte 2

Estudo das estruturas utilizadas para armazenar e manipular
coleções de informações.

**Principais conceitos:**

- Listas.
- Tuplas.
- Indexação.
- Fatiamento de sequências.
- Mutabilidade e imutabilidade.
- Métodos de listas.
- Manipulação de strings.
- Funções nativas.
- Biblioteca padrão do Python.

**Exemplo prático:**

```python
"""Análise básica de tempos de execução."""

execution_times = [12.5, 15.2, 10.8, 20.1, 14.3]

average_time = sum(execution_times) / len(execution_times)

print(f"Tempo médio: {average_time:.2f} minutos")
print(f"Menor tempo: {min(execution_times):.2f} minutos")
print(f"Maior tempo: {max(execution_times):.2f} minutos")
```

**Aplicações em Ciência e Engenharia de Dados:**

- Manipulação de registros.
- Organização de conjuntos de dados.
- Tratamento de coleções.
- Processamento de informações em memória.
- Preparação de dados para análise.

[Notebook da Semana 3](./COM110-semana-3.ipynb)

### Semana 4 — Criação de Programas

Desenvolvimento de programas organizados em funções,
com mecanismos de entrada, processamento e saída de dados.

**Principais conceitos:**

- Definição de funções.
- Parâmetros e argumentos.
- Retorno de valores.
- Escopo de variáveis.
- Entrada de dados com input().
- Saída de dados com print().
- Modularização.
- Reutilização de código.
- Docstrings.
- Documentação de programas.

**Exemplo prático:**

```python
"""Funções para cálculo de indicadores operacionais."""


def calculate_availability(
    available_hours: float,
    total_hours: float,
) -> float:
    """Calcula o percentual de disponibilidade observada."""
    if total_hours <= 0:
        raise ValueError("O período total deve ser positivo.")

    if not 0 <= available_hours <= total_hours:
        raise ValueError("O tempo disponível é inválido.")

    return available_hours / total_hours * 100


availability = calculate_availability(330.85, 336)

print(f"Disponibilidade: {availability:.2f}%")
```

**Aplicações profissionais:**

- Desenvolvimento de funções reutilizáveis.
- Criação de bibliotecas internas.
- Construção de componentes de ETL.
- Padronização de regras de negócio.
- Desenvolvimento de sistemas modulares.

[Notebook da Semana 4](./COM110-semana-4.ipynb)

### Semana 5 — Estruturas de Condição

Estudo das estruturas que permitem aos programas tomar decisões
com base em condições previamente definidas.

**Principais conceitos:**

- Expressões booleanas.
- Estruturas condicionais simples.
- Estruturas condicionais compostas.
- Condições múltiplas.
- Condições aninhadas.
- Operadores relacionais.
- Operadores lógicos.
- Instruções if, elif e else.

**Exemplo prático:**

```python
"""Classificação de execuções de pipelines."""

execution_status = "FAILED"

if execution_status == "SUCCEEDED":
    message = "Execução concluída com sucesso."
elif execution_status == "FAILED":
    message = "Falha identificada. Investigar ocorrência."
elif execution_status == "RUNNING":
    message = "Execução em andamento."
else:
    message = "Status não mapeado."

print(message)
```

**Aplicações em Engenharia de Dados:**

- Classificação de status de execução.
- Validação de regras de negócio.
- Identificação de inconsistências.
- Processamento condicional.
- Classificação de incidentes.
- Implementação de alertas.

[Notebook da Semana 5](./COM110-semana-5.ipynb)

### Semana 6 — Estruturas de Repetição

Estudo dos mecanismos utilizados para executar instruções
repetidamente de maneira controlada.

**Principais conceitos:**

- Estruturas iterativas.
- Laço for.
- Laço while.
- Função range().
- Contadores.
- Acumuladores.
- Iteração sobre coleções.
- Repetições aninhadas.
- Instrução break.
- Instrução continue.
- Instrução pass como operação sem efeito.

**Exemplo prático:**

```python
"""Contabilização de execuções com falha."""

execution_statuses = [
    "SUCCEEDED",
    "FAILED",
    "SUCCEEDED",
    "FAILED",
    "RUNNING",
]

failure_count = 0

for status in execution_statuses:
    if status == "FAILED":
        failure_count += 1

print(f"Quantidade de falhas: {failure_count}")
```

**Aplicações em Ciência e Engenharia de Dados:**

- Processamento de registros.
- Automação de tarefas repetitivas.
- Processamento de arquivos.
- Validação de conjuntos de dados.
- Agregação de resultados.
- Monitoramento de execuções.

[Notebook da Semana 6](./COM110-semana-6.ipynb)

### Semana 7 — Vetores e Matrizes

Estudo das estruturas de dados multidimensionais e sua utilização
na representação de informações tabulares e problemas matemáticos.

**Principais conceitos:**

- Listas unidimensionais.
- Listas multidimensionais.
- Matrizes.
- Linhas e colunas.
- Indexação multidimensional.
- Percurso de matrizes.
- Operações com estruturas matriciais.
- Representação de conjuntos de dados.

**Exemplo prático:**

```python
"""Representação matricial de métricas operacionais."""

execution_metrics = [
    [100, 95, 5],
    [150, 145, 5],
    [200, 190, 10],
]

for total, successful, failed in execution_metrics:
    success_rate = successful / total * 100

    print(
        f"Total: {total} | "
        f"Falhas: {failed} | "
        f"Sucesso: {success_rate:.2f}%"
    )
```

**Aplicações em Ciência de Dados:**

- Representação de conjuntos de dados tabulares.
- Operações matriciais.
- Fundamentos da álgebra linear computacional.
- Representação de imagens digitais.
- Manipulação de características de modelos.
- Fundamentos de Machine Learning e Deep Learning.

[Notebook da Semana 7](./COM110-semana-7.ipynb)

### Semana 8 — Depuração de Programas e Revisão

Estudo dos procedimentos utilizados para identificar, investigar
e corrigir problemas durante o desenvolvimento de programas.

**Principais conceitos:**

- Erros de sintaxe.
- Erros de execução.
- Erros lógicos.
- Depuração de programas.
- Tratamento de exceções.
- Testes de software.
- Validação de entradas.
- Revisão de código.
- Identificação de casos extremos.

**Exemplo prático:**

```python
"""Exemplo de tratamento de exceções."""

try:
    value = int(input("Informe um número inteiro: "))

    print(f"Valor informado: {value}")

except ValueError:
    print("Entrada inválida. Informe um número inteiro.")
```

**Aplicações profissionais:**

- Investigação de falhas.
- Diagnóstico de incidentes.
- Melhoria da confiabilidade de aplicações.
- Sustentação de sistemas.
- Prevenção de erros em pipelines de dados.
- Testes e validação de componentes.

## 6. Materiais de estudo

| Material | Acesso |
| --- | --- |
| Semana 1 | [Jupyter Notebook](./COM110-semana-1.ipynb) |
| Semana 2 | [Jupyter Notebook](./COM110-semana-2.ipynb) |
| Semana 3 | [Jupyter Notebook](./COM110-semana-3.ipynb) |
| Semana 4 | [Jupyter Notebook](./COM110-semana-4.ipynb) |
| Semana 5 | [Jupyter Notebook](./COM110-semana-5.ipynb) |
| Semana 6 | [Jupyter Notebook](./COM110-semana-6.ipynb) |
| Semana 7 | [Jupyter Notebook](./COM110-semana-7.ipynb) |
| Resumo visual | [Acessar PDF](./COM110-Resumo-Visual.pdf) |
| Plano de ensino | [Acessar](https://assets.univesp.br/blackboard/plano-de-ensino/disciplinas/COM110.html) |

## 7. Fundamentos de programação estudados

### 7.1. Tipos de dados em Python

| Tipo | Descrição | Exemplo |
| --- | --- | --- |
| int | Número inteiro | 100 |
| float | Número de ponto flutuante | 10.5 |
| str | Cadeia de caracteres | "Python" |
| bool | Valor booleano | True |
| list | Sequência mutável | [1, 2, 3] |
| tuple | Sequência imutável | (1, 2, 3) |
| NoneType | Ausência de valor | None |

### 7.2. Operadores aritméticos

| Operador | Operação |
| --- | --- |
| + | Adição |
| - | Subtração |
| * | Multiplicação |
| / | Divisão |
| // | Divisão com arredondamento para baixo |
| % | Módulo |
| ** | Potenciação |

### 7.3. Operadores relacionais

| Operador | Operação |
| --- | --- |
| == | Igualdade |
| != | Diferença |
| > | Maior que |
| < | Menor que |
| >= | Maior ou igual |
| <= | Menor ou igual |

### 7.4. Operadores lógicos

| Operador | Descrição |
| --- | --- |
| and | Conjunção lógica |
| or | Disjunção lógica |
| not | Negação lógica |

### 7.5. Estruturas de controle

| Estrutura | Finalidade |
| --- | --- |
| if | Executar instruções sob determinada condição |
| elif | Avaliar condições adicionais |
| else | Executar uma alternativa |
| for | Iterar sobre elementos de uma coleção |
| while | Repetir enquanto uma condição for verdadeira |
| break | Interromper um laço |
| continue | Avançar para a próxima iteração |
| pass | Representar uma instrução sem efeito |

### 7.6. Fluxo de desenvolvimento de um algoritmo

```mermaid
flowchart TD
    A[Identificação do problema] --> B[Definição das entradas]
    B --> C[Construção do algoritmo]
    C --> D[Implementação em Python]
    D --> E[Testes e validação]
    E --> F{Resultado correto?}
    F -->|Não| G[Depuração e correção]
    G --> D
    F -->|Sim| H[Documentação]
    H --> I[Disponibilização da solução]
```

### 7.7. Boas práticas de programação

Os projetos complementares deste repositório deverão considerar
as convenções da PEP 8 e práticas de desenvolvimento de software.

| Prática | Finalidade |
| --- | --- |
| PEP 8 | Padronização e legibilidade do código |
| PEP 257 | Convenções para docstrings |
| Type hints | Explicitação dos tipos esperados |
| Modularização | Separação de responsabilidades |
| Clean Code | Clareza e facilidade de manutenção |
| Logging | Registro de eventos e falhas |
| Exception Handling | Tratamento de condições excepcionais |
| Unit Testing | Validação de componentes individuais |
| Git | Controle de versões |
| README | Documentação de utilização do projeto |

## 8. Competências desenvolvidas

### Competências computacionais

- Lógica de programação.
- Pensamento algorítmico.
- Decomposição de problemas.
- Estruturas de controle.
- Manipulação de dados.
- Desenvolvimento de funções.
- Modularização de programas.
- Depuração de código.
- Documentação técnica.
- Fundamentos de testes de software.

### Tecnologias e ferramentas

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Jupyter](https://img.shields.io/badge/Jupyter-F37626?logo=jupyter&logoColor=white)
![Git](https://img.shields.io/badge/Git-F05032?logo=git&logoColor=white)
![GitHub](https://img.shields.io/badge/GitHub-181717?logo=github&logoColor=white)
![VSCode](https://img.shields.io/badge/VS%20Code-007ACC)
![Pytest](https://img.shields.io/badge/Pytest-0A9EDC?logo=pytest&logoColor=white)

As ferramentas complementares serão utilizadas conforme
as necessidades dos projetos independentes.

### Aplicações profissionais

| Área | Aplicação |
| --- | --- |
| Ciência de Dados | Manipulação, transformação e análise de dados |
| Engenharia de Dados | Desenvolvimento de pipelines e automações |
| Machine Learning | Implementação de algoritmos e preparação de dados |
| MLOps | Automatização de processos e experimentos |
| Business Intelligence | Cálculo de indicadores e processamento de informações |
| Data Quality | Validação de registros e regras de negócio |
| Data Observability | Monitoramento de eventos, métricas e falhas |
| Engenharia de Software | Desenvolvimento e manutenção de aplicações |
| Sustentação de Sistemas | Diagnóstico de erros e automação operacional |

## 9. Projetos complementares propostos

Os projetos abaixo representam propostas de desenvolvimento
independente para aplicação dos fundamentos de programação
estudados na disciplina.

| Projeto | Descrição | Tecnologias |
| --- | --- | --- |
| Python ETL Framework | Desenvolvimento de um mecanismo modular de extração, transformação e carregamento de dados | Python, Pandas, SQLite, Pytest |
| Data Quality Validation Engine | Motor de validação de registros, tipos, duplicidades e regras de negócio | Python, Pandas, Pandera, Pytest |
| Pipeline Execution Log Analyzer | Processamento de logs para identificação de falhas, duração de execuções e indicadores operacionais | Python, Logging, Pandas, Streamlit |
| Matrix Operations Toolkit | Biblioteca de operações matriciais implementadas com estruturas básicas do Python | Python, NumPy, Pytest |
| Automated Incident Triage Engine | Classificação de incidentes de dados mediante regras condicionais e critérios de severidade | Python, JSON, SQLite, Pytest |

### Objetivos dos projetos

- Aplicar os fundamentos da lógica de programação.
- Desenvolver aplicações modulares.
- Implementar componentes reutilizáveis.
- Automatizar tarefas relacionadas à Engenharia de Dados.
- Desenvolver mecanismos de validação.
- Implementar tratamento de exceções.
- Criar testes automatizados.
- Aplicar boas práticas de programação.
- Utilizar documentação técnica.
- Consolidar um portfólio de soluções computacionais.

## 10. Estrutura proposta do diretório

```text
COM110-Algoritmos-e-Programacao-I/
├── README.md
├── COM110-semana-1.ipynb
├── COM110-semana-2.ipynb
├── COM110-semana-3.ipynb
├── COM110-semana-4.ipynb
├── COM110-semana-5.ipynb
├── COM110-semana-6.ipynb
├── COM110-semana-7.ipynb
├── COM110-Resumo-Visual.pdf
└── projetos/
    ├── python-etl-framework/
    ├── data-quality-validation-engine/
    ├── pipeline-execution-log-analyzer/
    ├── matrix-operations-toolkit/
    └── automated-incident-triage-engine/
```

### Estrutura padrão dos projetos complementares

```text
nome-do-projeto/
├── README.md
├── requirements.txt
├── pyproject.toml
├── .gitignore
├── data/
├── docs/
├── src/
│   ├── __init__.py
│   └── main.py
└── tests/
    ├── __init__.py
    └── test_main.py
```

A estrutura será adaptada às necessidades específicas
de cada projeto.

## 11. Bibliografia

### Bibliografia básica

- MILLER, B.; RANUM, D.
  **Como pensar como um cientista da computação.**
  Panda, 2019.

- PERKOVIC, L.
  **Introdução à computação usando Python: um foco no desenvolvimento de aplicações.**
  São Paulo: LTC, 2016.

### Bibliografia complementar

- DOWNEY, A.
  **Pense Python: pense como um cientista da computação.**
  São Paulo: Novatec, 2016.

- FREEMAN, E.
  **Use a Cabeça! Aprenda programar.**
  Rio de Janeiro: Alta Books, 2019.

- KON, F.
  **Introdução à Ciência da Computação em Python.**
  Coursera, 2019.

## 12. Referências e recursos adicionais

### Formação acadêmica

- [UNIVESP — Portal Institucional](https://univesp.br/)
- [UNIVESP — Plano de Ensino COM110](https://assets.univesp.br/blackboard/plano-de-ensino/disciplinas/COM110.html)
- [UNIVESP TV](https://www.youtube.com/@univesptv)
- [USP — Como Pensar como um Cientista da Computação](https://panda.ime.usp.br/pensepy/static/pensepy/index.html)

### Linguagem Python

- [Python — Documentação Oficial](https://docs.python.org/pt-br/3/)
- [Python — Tutorial](https://docs.python.org/pt-br/3/tutorial/)
- [Python — PEP 8](https://peps.python.org/pep-0008/)
- [Python — PEP 257](https://peps.python.org/pep-0257/)

### Ferramentas e bibliotecas

- [Jupyter Notebook](https://jupyter.org/)
- [Pandas](https://pandas.pydata.org/)
- [NumPy](https://numpy.org/)
- [Pytest](https://docs.pytest.org/)
- [Streamlit](https://streamlit.io/)
- [Pandera](https://pandera.readthedocs.io/)
- [Git](https://git-scm.com/)
- [GitHub Docs](https://docs.github.com/)

## 13. Mantenedor do repositório

**Ricardo Oliveira Junqueira Leite**

Bacharel em Ciência de Dados pela Universidade Virtual
do Estado de São Paulo — UNIVESP.

[LinkedIn](https://www.linkedin.com/in/ricardo-oliveira-junqueira-leite/)

## 14. Aviso acadêmico e direitos autorais

Este repositório possui finalidade educacional, acadêmica
e profissional, reunindo anotações pessoais, sínteses de estudo,
exemplos de programação e propostas de projetos independentes.

Os conteúdos e materiais didáticos institucionais pertencem
aos respectivos autores e à UNIVESP.

O mantenedor participou da disciplina na condição de discente,
não reivindicando a autoria dos conteúdos institucionais nem
representando oficialmente a instituição.

Os projetos complementares destinam-se à aplicação prática
dos conhecimentos estudados e ao desenvolvimento do portfólio
profissional.
