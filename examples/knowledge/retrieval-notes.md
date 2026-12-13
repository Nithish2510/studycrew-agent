# Retrieval-augmented generation

Retrieval-augmented generation (RAG) combines information retrieval with text generation. A retriever selects passages from a knowledge collection, and the language model uses those passages as context when composing an answer.

Lexical retrieval ranks passages using terms shared by the query and documents. BM25 is a common ranking family that accounts for term frequency, document frequency, and document length. It is fast and explainable, but it can miss a relevant passage when the query and note use different words.

The source collection is commonly split into chunks. Chunk size trades context against retrieval precision. Each returned passage should carry source metadata so a reader can inspect where the answer came from.
