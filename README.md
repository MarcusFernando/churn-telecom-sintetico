# Churn de telecomunicações — experimento em CPU

[![testes](https://github.com/MarcusFernando/churn-telecom-sintetico/actions/workflows/testes.yml/badge.svg?branch=main)](https://github.com/MarcusFernando/churn-telecom-sintetico/actions/workflows/testes.yml)

**Os dados são sintéticos, conforme declaração do depositante; não representam clientes reais.** O gerador não foi verificado independentemente.

Classificação binária com divisão determinística por ID, baseline de prevalência e regressão logística. O pré-processamento é ajustado apenas no treino. O protocolo está em PROTOCOL.md.

## Como executar

Python 3.11 em Linux; requer rede apenas para instalar dependências. Execute no diretório do projeto:

    python3 -m venv .venv
    .venv/bin/pip install -r requirements.txt
    .venv/bin/python -m unittest -v test_churn
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 .venv/bin/python eval.py

O último comando imprime JSON na saída padrão. Na cópia de teste: 79.877 linhas de treino e 20.123 de teste; a prevalência de teste é 33,03%. Avaliação apenas descritiva.

## Dados e licenças

O código é MIT (LICENSE). A base foi declarada sintética e Apache 2.0 pelo depositante, na ficha https://www.kaggle.com/datasets/dhrubangtalukdar/telco-customer-churn-data ; seu nome público é Dhrubang Talukdar. A licença dos dados é separada: LICENSE-DADOS-APACHE-2.0.txt. CSV sem modificações, SHA-256 `6e1fe14a709655ae9952d16d6ed98ca22fa08d7d647d98099b624f853f61cb03`.

## Limitações

Gerador não auditado; divisão não temporal; ausência de validação externa, equidade e dados reais. O desempenho no gerador não prova generalização ou causalidade e não permite estimar receita. Variáveis correlacionadas podem dividir importâncias. Dependências têm licenças próprias.
