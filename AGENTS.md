# Repository guidance

- Keep the V1 architecture small: Streamlit UI, GitHub REST client, text processing, embedding wrapper, and ranking module.
- Production search must be dynamic and topic agnostic. Do not depend on SQL datasets or generated local artifacts.
- Keep NumPy as the production similarity implementation. FAISS and lexical/hybrid methods are optional experiments.
- Do not run code found in external repositories. Display their content only as escaped/plain text.
- Keep external calls bounded and unit tests offline with mocked HTTP and embeddings.
- Never add secrets, downloaded models, generated embeddings, or collected repository contents to Git.
- Do not claim tests, benchmarks, or deployment checks that were not executed.
