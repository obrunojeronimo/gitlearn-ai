# GitLearn AI

[![Abrir no Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://gitlearn-ai.streamlit.app/)

**Aplicação online:** [gitlearn-ai.streamlit.app](https://gitlearn-ai.streamlit.app/)

Descubra repositórios públicos do GitHub para aprender um assunto. Pesquise em português ou inglês, informe um objetivo de aprendizagem e explore repositórios classificados com base nos metadados e no conteúdo do README.

> V1.0.0. Os resultados são sugestões automáticas, não certificações de qualidade educacional.

## Problema

Encontrar um bom ponto de partida entre os repositórios do GitHub leva tempo. O GitLearn AI pesquisa repositórios públicos sobre qualquer tema, recupera uma quantidade limitada de texto dos READMEs e usa similaridade semântica multilíngue para destacar possíveis materiais de aprendizagem.

## Funcionalidades

- Busca dinâmica na API REST do GitHub; não depende de um catálogo estático de SQL.
- Pequena expansão bilíngue da consulta e deduplicação de candidatos.
- Embeddings Multilingual E5 com prefixos `query:` e `passage:` e vetores normalizados.
- Ranking semântico em CPU com NumPy, trechos de evidência e heurística simples de material educacional.
- Limites de entrada, timeout, número de candidatos, bytes de README e cache do Streamlit.
- Token GitHub opcional; sem token, a aplicação fica sujeita aos limites anônimos mais baixos da API.
- Experimentos com BM25/RRF e FAISS mantidos fora do fluxo de produção.

## Arquitetura

```text
Formulário Streamlit
    -> Busca de repositórios no GitHub (3 variantes pequenas)
    -> Deduplicação por ID e recuperação limitada de READMEs
    -> Limpeza de Markdown/HTML e chunks baseados no tokenizer
    -> Multilingual E5 (query: / passage:)
    -> Similaridade cosseno em NumPy e agregação por repositório
    -> Cartões com evidências
```

Consulte [arquitetura](docs/architecture.md), [decisões de engenharia](docs/engineering_decisions.md) e [limitações](docs/limitations.md).

## Tecnologias

Python 3.14, Streamlit, HTTPX, python-dotenv, PyTorch CPU, Sentence Transformers, `intfloat/multilingual-e5-small` e NumPy. FAISS está isolado em `requirements-benchmark.txt` e não é importado pelo app.

## Instalação local

Python 3.14 é o runtime configurado. No PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Opcionalmente, configure `GITHUB_TOKEN` em `.env` para aumentar os limites da API do GitHub. Use um token fine-grained sem permissões de repositório; a busca pública não precisa de acesso de escrita. Nunca envie `.env` ou segredos do Streamlit ao Git.

Execute a aplicação:

```powershell
python -m streamlit run app.py
```

Na primeira busca, Sentence Transformers baixa o modelo do Hugging Face para o cache do runtime. Não é necessário caminho local nem token Hugging Face para esse modelo público. A primeira inferência pode demorar mais enquanto o modelo carrega.

## Testes e verificações

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest -q
python -m pip check
python -m compileall -q app.py main.py src experiments
```

Os testes unitários simulam HTTP do GitHub e embeddings; não baixam modelos nem dependem de acesso externo. Consulte [instruções de deploy](docs/deployment.md).

## Experimentos e decisões de engenharia

Experimentos históricos geraram 822 chunks e 822 embeddings normalizados de 384 dimensões a partir da coleta inicial de 30 repositórios. O processamento identificou 23 chunks acima do limite de tokens do modelo; o app atual usa chunks baseados no tokenizer. O processamento inicial levou 50,15 segundos. Esses números são de experimentos locais históricos, não benchmarks atuais da produção.

O benchmark NumPy/FAISS cobriu 12 configurações e reportou 100% de coincidência de IDs, diferença máxima de scores de 0,00000018 e latência mediana menor para NumPy em cada configuração avaliada. Isso não prevê o desempenho em coleções maiores. NumPy permanece na produção porque o corpus testado era pequeno e não justificava a dependência adicional do FAISS. Detalhes: [notas de benchmark](docs/benchmark_results.md).

O score semântico é um sinal de ordenação, não uma probabilidade ou percentual de precisão. Estrelas indicam popularidade, não qualidade educacional. As decisões estão em [docs/engineering_decisions.md](docs/engineering_decisions.md).

## Limitações

- GitHub Search amostra uma parte pequena e limitada pela API dos repositórios públicos.
- Busca e disponibilidade dos READMEs dependem da disponibilidade e dos limites da API do GitHub.
- Similaridade pode deixar passar palavras exatas, favorecer correspondências temáticas amplas ou refletir READMEs incompletos/truncados.
- Uma heurística educacional simples pode classificar incorretamente. Estrelas não são tratadas como rótulo de qualidade.
- Os resultados não foram avaliados manualmente e devem ser conferidos na origem.
- READMEs são conteúdo externo, sujeito às licenças de seus autores; o app os mantém apenas em cache temporário do runtime.

Consulte [docs/limitations.md](docs/limitations.md).

## Próximos passos

- Coletar feedback sobre cobertura de temas e utilidade dos resultados.
- Melhorar a resiliência a limites da API e ao carregamento inicial do modelo com base em dados do deploy.
- Considerar avaliação mais ampla somente quando houver dados rotulados que possam ser licenciados e curados de forma responsável.

## Licença

Este projeto está licenciado sob a [Licença MIT](LICENSE). Os termos do modelo e das dependências estão nas notas de deploy.

## Autor

**Bruno Jeronimo** · [GitHub](https://github.com/obrunojeronimo) · [LinkedIn](https://www.linkedin.com/in/brunojeronimo/)

## Referências

- Wang et al., [Multilingual E5 Text Embeddings](https://arxiv.org/abs/2402.05672), 2024.
- [Cartão do modelo Multilingual E5 Small](https://huggingface.co/intfloat/multilingual-e5-small).
- [Documentação Sentence Transformers](https://sbert.net/).
- [GitHub REST API: busca de repositórios](https://docs.github.com/en/rest/search/search#search-repositories).
- [Documentação NumPy](https://numpy.org/doc/).
- [Documentação FAISS](https://github.com/facebookresearch/faiss).
- [Documentação Streamlit Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app).
