import os
import re
from dataclasses import dataclass
from pathlib import Path

POLICY_DIR = Path(__file__).resolve().parents[2] / "data" / "policies"


@dataclass
class RetrievedChunk:
    source: str
    text: str
    score: int


def _load_policy_texts() -> list[tuple[str, str]]:
    documents: list[tuple[str, str]] = []
    for path in sorted(POLICY_DIR.glob("*.md")):
        documents.append((path.name, path.read_text(encoding="utf-8")))
    return documents


def _split_with_langchain(text: str) -> list[str]:
    try:
        from langchain_text_splitters import RecursiveCharacterTextSplitter

        splitter = RecursiveCharacterTextSplitter(chunk_size=700, chunk_overlap=100)
        return splitter.split_text(text)
    except Exception:
        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
        return paragraphs or [text]


def _tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-zA-Z0-9_]+", text.lower()))


def retrieve_policy_chunks(question: str, top_k: int = 3) -> list[RetrievedChunk]:
    question_terms = _tokens(question)
    chunks: list[RetrievedChunk] = []

    for source, text in _load_policy_texts():
        for chunk in _split_with_langchain(text):
            chunk_terms = _tokens(chunk)
            score = len(question_terms.intersection(chunk_terms))
            chunks.append(RetrievedChunk(source=source, text=chunk, score=score))

    ranked = sorted(chunks, key=lambda item: item.score, reverse=True)
    return [chunk for chunk in ranked[:top_k] if chunk.score > 0] or ranked[:top_k]


def answer_policy_question(question: str) -> tuple[str, str, list[str]]:
    chunks = retrieve_policy_chunks(question)
    context = "\n\n".join(f"Source: {chunk.source}\n{chunk.text}" for chunk in chunks)
    sources = sorted({chunk.source for chunk in chunks})

    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL")

    if api_key and model:
        try:
            from langchain_core.prompts import ChatPromptTemplate
            from langchain_openai import ChatOpenAI

            prompt = ChatPromptTemplate.from_messages(
                [
                    (
                        "system",
                        "You answer questions using only the provided policy context. "
                        "If the answer is not in the context, say that the policy does not specify it.",
                    ),
                    (
                        "user",
                        "Context:\n{context}\n\nQuestion: {question}\n\nAnswer in 3-5 concise bullet points.",
                    ),
                ]
            )
            llm = ChatOpenAI(model=model, api_key=api_key, temperature=0)
            chain = prompt | llm
            result = chain.invoke({"context": context, "question": question})
            return result.content, "langchain_openai", sources
        except Exception:
            pass

    answer = (
        "Local retrieval mode was used. The most relevant policy snippets are:\n\n"
        + "\n\n".join(f"[{chunk.source}] {chunk.text[:450]}" for chunk in chunks)
    )
    return answer, "local_retrieval", sources
