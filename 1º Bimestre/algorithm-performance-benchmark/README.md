# Algorithm Performance Benchmark

Projeto complementar de aplicação prática — COM100, Pensamento Computacional,
Bacharelado em Ciência de Dados da UNIVESP.

## 1. Objetivo

Implementar e comparar algoritmos clássicos de busca e ordenação, relacionando
a complexidade assintótica à eficiência observada em experimentos reproduzíveis
com dados sintéticos.

O projeto investiga como o tamanho da entrada e a distribuição dos dados
influenciam o tempo de execução e o pico de memória alocada.

## 2. Algoritmos

| Categoria | Algoritmo | Melhor caso | Caso médio | Pior caso |
|---|---|---:|---:|---:|
| Busca | Linear Search | O(1) | O(n) | O(n) |
| Busca | Binary Search | O(1) | O(log n) | O(log n) |
| Ordenação | Selection Sort | O(n²) | O(n²) | O(n²) |
| Ordenação | Insertion Sort | O(n) | O(n²) | O(n²) |
| Ordenação | Merge Sort | O(n log n) | O(n log n) | O(n log n) |

As complexidades representam implementações convencionais e, para o caso
médio, pressupõem distribuições usuais das entradas. A busca binária exige
dados ordenados. Não é válida para listas arbitrariamente desordenadas.

As funções de ordenação devolvem uma nova lista e não alteram a entrada.
Selection Sort e Insertion Sort utilizam espaço auxiliar constante depois
de criada a cópia; o custo dessa cópia faz parte das medições. Merge Sort
implementa a divisão recursiva e utiliza O(n) de espaço auxiliar de pico.

## 3. Estrutura

```text
algorithm-performance-benchmark/
├── README.md
├── algorithm_benchmark/
│   ├── __init__.py
│   ├── __main__.py
│   ├── algorithms.py
│   ├── benchmark.py
│   └── plot.py
├── tests/
│   ├── test_algorithms.py
│   └── test_benchmark.py
├── example_results/
│   ├── benchmark.csv
│   ├── metadata.json
│   └── charts/
├── .gitignore
├── pyproject.toml
├── requirements.txt
└── requirements-dev.txt
```

| Componente | Responsabilidade |
|---|---|
| algorithms.py | Implementações isoladas e documentadas |
| benchmark.py | Cenários, validação, medições e exportação CSV |
| __main__.py | Interface de linha de comando |
| plot.py | Visualização dos resultados com Matplotlib |
| tests/ | Testes unitários e de integração |
| example_results/ | Resultados de uma execução real de referência |

## 4. Requisitos e execução

Python 3.10 ou superior. O benchmark e os testes com unittest utilizam somente
a biblioteca padrão do Python. Matplotlib é necessário apenas para os gráficos.

### 4.1. Preparar o ambiente

No Windows, usando PowerShell:

```powershell
cd algorithm-performance-benchmark
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

No Linux ou macOS:

```bash
cd algorithm-performance-benchmark
python3 -m venv .venv
source .venv/bin/activate
```

Execute os comandos seguintes na raiz do projeto.

### 4.2. Executar o benchmark

```bash
python -m algorithm_benchmark
```

Parâmetros explícitos:

```bash
python -m algorithm_benchmark --sizes 100 500 1000 --repetitions 7 --search-calls 1000 --seed 42 --output results
```

Os arquivos `results/benchmark.csv` e `results/metadata.json` serão gerados.

Para conhecer todas as opções:

```bash
python -m algorithm_benchmark --help
```

Evite começar com listas muito grandes: Selection Sort e Insertion Sort
podem apresentar custos quadráticos.

### 4.3. Gerar gráficos

```bash
python -m pip install -r requirements.txt
python -m algorithm_benchmark.plot --input results/benchmark.csv --output results/charts
```

Os gráficos são salvos em PNG. Os arquivos de referência já estão disponíveis
em [example_results/charts/](example_results/charts/).

### 4.4. Executar os testes

Sem dependências externas:

```bash
python -m unittest discover -s tests -v
```

Opcionalmente, instale as ferramentas de desenvolvimento:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
python -m ruff check .
```

## 5. Metodologia experimental

### 5.1. Cenários de busca

Ambas as buscas recebem a mesma lista ordenada de inteiros, sem duplicatas,
com o alvo:

- na primeira posição;
- na posição central;
- na última posição;
- ausente da lista.

A preparação da lista é realizada antes da medição. Dessa forma, os resultados
da busca binária não incluem o custo de ordenar uma coleção desordenada.

### 5.2. Cenários de ordenação

Cada algoritmo recebe os mesmos valores por tamanho e cenário:

- permutação aleatória;
- dados previamente ordenados;
- dados em ordem inversa;
- dados com valores repetidos.

A geração é determinística, utilizando uma semente pseudoaleatória. Antes
de medir o desempenho, o resultado de cada ordenação é conferido com a função
nativa `sorted()`, e a entrada é verificada para garantir que não foi alterada.

### 5.3. Tempo de execução

A medição utiliza `timeit.Timer.repeat()`, com uma chamada de aquecimento.
Por padrão são realizadas sete repetições. Buscas muito rápidas são executadas
mil vezes por repetição; ordenações são executadas uma vez por repetição.
O tempo registrado é normalizado por chamada e apresentado em microssegundos.

São registradas a mediana, a menor e a maior duração das repetições.
O tempo inclui a chamada da função e a criação da saída.

### 5.4. Memória

A medição de memória ocorre em uma execução separada mediante `tracemalloc`.
A entrada é preparada antes do início do rastreamento.

A métrica é o pico de alocações Python rastreadas durante uma chamada, em KiB.
Não equivale ao consumo total de RAM do processo, nem ao RSS, e não representa
necessariamente alocações realizadas fora do alocador monitorado pelo Python.

### 5.5. Dicionário dos dados

| Campo | Descrição |
|---|---|
| category | Busca ou ordenação |
| algorithm | Nome técnico do algoritmo |
| scenario | Distribuição da entrada ou localização do alvo |
| size | Número de elementos |
| repetitions | Número de repetições |
| calls_per_repetition | Chamadas em cada repetição de tempo |
| seed | Semente pseudoaleatória |
| median_us | Tempo mediano em µs por chamada |
| minimum_us | Menor tempo em µs por chamada |
| maximum_us | Maior tempo em µs por chamada |
| peak_kib | Pico de alocação rastreada em KiB |

## 6. Resultados de referência

A execução de referência contém 60 combinações de algoritmo, cenário e tamanho
de entrada: 20 combinações por tamanho, com 100, 500 e 1.000 elementos.

Os resultados completos estão em [benchmark.csv](example_results/benchmark.csv),
com parâmetros e ambiente registrados em [metadata.json](example_results/metadata.json).

### 6.1. Busca na última posição

![Comparação da busca linear e binária](example_results/charts/search_last.png)

Para entradas ordenadas de 1.000 elementos, a busca binária apresentou tempo
mediano menor que a busca linear quando o alvo estava na última posição.
A vantagem depende da posição do alvo e das condições do experimento.

### 6.2. Ordenação de entradas aleatórias

![Comparação de ordenação](example_results/charts/sorting_random.png)

Para 1.000 elementos aleatórios, Merge Sort apresentou tempo mediano menor
que Selection Sort e Insertion Sort. Entretanto, apresentou maior pico de
memória alocada entre as três implementações nessa configuração.

### 6.3. Ordenação de entradas já ordenadas

![Comparação em entradas ordenadas](example_results/charts/sorting_sorted.png)

A redução de movimentações torna Insertion Sort particularmente eficiente
quando a entrada já está ordenada.

### 6.4. Limitações

- Os tempos são dependentes do hardware, do interpretador, do sistema
  operacional e de outros processos em execução.
- A ordem dos experimentos é fixa e pode introduzir efeitos de cache ou
  aquecimento; não foi aplicado um desenho experimental aleatorizado.
- Os algoritmos são implementações didáticas em Python, não benchmarks das
  implementações otimizadas de bibliotecas de produção.
- Os resultados não provam formalmente as complexidades assintóticas.
- A busca binária pressupõe uma sequência ordenada e acesso por índice.
- A medição de memória não representa toda a memória do processo.

## 7. Qualidade de código

- Nomes em inglês e em snake_case para funções e variáveis.
- Indentação de quatro espaços.
- Limite de 79 caracteres nas linhas de código.
- Type hints e docstrings em português.
- Separação entre algoritmos, experimento, interface e visualização.
- Testes de entradas vazias, duplicatas, valores negativos, entradas
  desordenadas, resultados, não mutação e exportação CSV.
- Configuração de Ruff e suporte a Pytest.

Os 10 métodos de teste passaram em uma execução com unittest. A análise
estática do Ruff não foi executada no ambiente de referência porque a
ferramenta não estava instalada; a configuração está disponível para
validação posterior.

## 8. Aplicação em Engenharia de Dados

Os fundamentos são aplicáveis à seleção de estratégias de processamento,
indexação, organização de conjuntos de dados e otimização de pipelines.

Este projeto não pretende reproduzir o funcionamento interno de mecanismos
como Spark ou bancos de dados. Seu propósito é demonstrar o raciocínio
algorítmico e a metodologia de avaliação de desempenho.

## 9. Referências

- [UNIVESP — Plano de Ensino COM100](https://assets.univesp.br/blackboard/plano-de-ensino/disciplinas/COM100.html)
- [PEP 8 — Style Guide for Python Code](https://peps.python.org/pep-0008/)
- [PEP 257 — Docstring Conventions](https://peps.python.org/pep-0257/)
- [Python — timeit](https://docs.python.org/3/library/timeit.html)
- [Python — tracemalloc](https://docs.python.org/3/library/tracemalloc.html)
- [Python — unittest](https://docs.python.org/3/library/unittest.html)
- [Matplotlib](https://matplotlib.org/)

## 10. Sobre o mantenedor e créditos

**Ricardo Oliveira Junqueira Leite**

Bacharel em Ciência de Dados pela Universidade Virtual do Estado de São Paulo
(UNIVESP).

[LinkedIn](https://www.linkedin.com/in/ricardo-oliveira-junqueira-leite/)

Este projeto é uma iniciativa complementar de portfólio acadêmico e
profissional, sem vínculo institucional oficial com a UNIVESP. O código foi
elaborado com apoio de inteligência artificial e deve ser estudado, revisado
e validado pelo mantenedor antes da publicação.

A disciplina e os materiais didáticos institucionais pertencem à UNIVESP
e aos respectivos autores. Não são redistribuídos neste projeto.
