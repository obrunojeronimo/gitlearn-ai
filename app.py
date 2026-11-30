"""Streamlit presentation and request orchestration for GitLearn AI."""
import logging
import threading
import time
from urllib.parse import urlsplit

import httpx
import streamlit as st

from src.embeddings.embedding_model import EmbeddingModel
from src.ingestion.github_client import GitHubClient
from src.ranking.ranker import (
    deduplicate_repositories,
    expand_github_queries,
    rank_repositories,
    topic_query,
)

LOGGER = logging.getLogger(__name__)
MAX_CANDIDATES = 16
RESULT_COUNT = 10
SEARCH_COOLDOWN_SECONDS = 20

st.set_page_config(page_title="GitLearn AI", page_icon="📚", layout="centered")


def _github_token() -> str:
    """Read one optional GitHub credential without rendering or logging it."""
    try:
        value = st.secrets.get("GITHUB_TOKEN", "")
    except (FileNotFoundError, KeyError):
        value = ""
    return str(value).strip()


@st.cache_data(ttl=3600, max_entries=32, show_spinner=False)
def discover(topic: str, token: str = "") -> list[dict]:
    queries = expand_github_queries(topic)
    github = GitHubClient(token=token or None)
    try:
        groups = [github.search_repositories(query, limit=6) for query in queries]
        candidates = deduplicate_repositories(groups, limit=MAX_CANDIDATES)
        records = []
        for repo in candidates:
            full_name = repo.get("full_name")
            url = repo.get("html_url")
            if (
                not isinstance(full_name, str)
                or not isinstance(url, str)
                or urlsplit(url).scheme != "https"
                or urlsplit(url).netloc.lower() != "github.com"
                or url.rstrip("/").lower() != f"https://github.com/{full_name}".lower()
            ):
                continue
            readme = github.get_readme(full_name)
            records.append({
                "id": repo["id"],
                "name": full_name,
                "url": url,
                "description": repo.get("description") or "",
                "topics": repo.get("topics") or [],
                "stars": repo.get("stargazers_count", 0),
                "readme": readme,
            })
        return records
    finally:
        github.close()


@st.cache_resource(show_spinner=False)
def load_model():
    return EmbeddingModel(), threading.Lock()


@st.cache_data(ttl=3600, max_entries=64, show_spinner=False)
def search(topic: str, goal: str, token: str = "") -> list[dict]:
    repositories = discover(topic, token)
    if not repositories:
        return []
    model, lock = load_model()
    with lock:
        return rank_repositories(repositories, topic, goal, model)


st.title("GitLearn AI")
st.caption("Descubra repositórios do GitHub para aprender novas habilidades.")
st.markdown("Pesquise um tema em português ou inglês e explore materiais de aprendizagem classificados por relevância semântica.")

with st.form("search_form"):
    topic = st.text_input("O que você quer aprender?", placeholder="Python para ciência de dados, React, C++, agentes de IA…", max_chars=100)
    goal = st.text_input("Objetivo de aprendizagem (opcional)", placeholder="Exercícios práticos, do básico ao avançado…", max_chars=180)
    submitted = st.form_submit_button("Buscar repositórios", type="primary", use_container_width=True)

if submitted:
    normalized_topic = topic_query(topic)
    if not normalized_topic:
        st.warning("Informe um tema para pesquisar.")
    elif len(goal.strip()) > 180:
        st.warning("O objetivo pode ter até 180 caracteres.")
    elif time.monotonic() - st.session_state.get("last_search_at", 0.0) < SEARCH_COOLDOWN_SECONDS:
        st.info("Aguarde alguns segundos antes de iniciar outra busca.")
    else:
        st.session_state["last_search_at"] = time.monotonic()
        try:
            with st.spinner("Consultando o GitHub e analisando os materiais…"):
                results = search(normalized_topic, goal.strip(), _github_token())
        except httpx.HTTPStatusError as exc:
            status = exc.response.status_code
            if status in (403, 429):
                st.error("O GitHub limitou esta consulta. Tente novamente mais tarde ou configure um token de acesso público.")
            elif status == 401:
                st.error("A credencial configurada para o GitHub foi rejeitada.")
            else:
                st.error(f"A API do GitHub retornou o código {status}.")
        except httpx.RequestError:
            st.error("Não foi possível conectar ao GitHub. Tente novamente.")
        except ValueError as exc:
            st.warning(str(exc))
        except Exception:
            LOGGER.exception("Search failed")
            st.error("Não foi possível concluir a análise. Tente novamente mais tarde.")
        else:
            if not results:
                st.info("Não encontramos candidatos suficientemente relevantes. Tente reformular o tema ou o objetivo.")
            else:
                st.caption(f"{len(results)} resultados relevantes entre até {MAX_CANDIDATES} repositórios analisados. As estrelas indicam popularidade, não qualidade educacional.")
                for position, repo in enumerate(results[:RESULT_COUNT], 1):
                    with st.container(border=True):
                        st.subheader(f"{position}. {repo['name']}")
                        st.text(repo["description"] or "Sem descrição.")
                        st.caption(f"{int(repo['stars']):,} estrelas · score de ranking: {repo['score']:.3f} (não é uma probabilidade)")
                        if not repo["has_readme"]:
                            st.caption("README indisponível; o ranking usa os metadados do repositório.")
                        with st.expander("Evidência textual"):
                            st.text(repo["evidence"] or "Sem evidência textual disponível.")
                        st.link_button("Abrir no GitHub", repo["url"])

st.divider()
st.caption("GitLearn AI v1.0.0 · GitHub REST API + Multilingual E5 + NumPy. Resultados automáticos podem conter erros; confira o conteúdo e as licenças nos repositórios de origem.")
