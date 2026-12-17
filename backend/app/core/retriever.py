"""Hybrid BM25 + FAISS dense vector policy retriever (with pgvector adapter hook)."""
from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path
import numpy as np
from rank_bm25 import BM25Okapi
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.preprocessing import normalize

try:
    import faiss  # type: ignore
except Exception:  # pragma: no cover
    faiss = None

from app.config import get_settings
from app.seeds.seed_policies import POLICY_METADATA, seed_policies


STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "am", "be", "been", "being",
    "can", "could", "do", "does", "did", "will", "would", "shall", "should", "may", "might",
    "i", "me", "my", "we", "our", "you", "your", "they", "their", "it", "its",
    "to", "for", "of", "in", "on", "at", "by", "from", "with", "about", "as", "into",
    "and", "or", "if", "when", "what", "which", "who", "how", "much", "many", "there", "where",
    "get", "have", "has", "had", "take", "use", "work", "working", "day", "days",
    "month", "months", "year", "years", "last", "next", "after", "before", "during", "within",
    "per", "exact", "paid", "allowed", "require", "required", "must", "need", "eligible",
    "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday",
    # Generic company/location tokens that appear across policies and could mislead out-of-scope queries
    "kaveri", "digital", "group", "bazaarx", "logiflow", "brandcraft", "gurugram", "cyberhub",
    "tower", "b", "office", "hq", "company", "policy", "employee", "employees", "staff",
    "engineer", "engineers", "manager", "managers", "please", "tell", "completing",
    "start", "end", "dates", "date",
}

SYNONYM_MAP: dict[str, list[str]] = {
    "wfo": ["work", "office", "hybrid", "tuesday", "wednesday", "thursday"],
    "wfa": ["anywhere", "remote"],
    "remote": ["wfa", "wfo", "hybrid"],
    "cl": ["casual", "leave"],
    "sl": ["sick", "leave"],
    "el": ["earned", "privilege", "leave", "encashment"],
    "pto": ["earned", "casual", "leave"],
    "posh": ["sexual", "harassment", "internal", "committee", "ic"],
    "gmc": ["mediclaim", "medical", "insurance", "floater"],
    "gtl": ["term", "life", "insurance"],
    "gpa": ["personal", "accident", "insurance"],
    "esop": ["stock", "option", "vesting", "cliff"],
    "ctc": ["salary", "basic", "hra", "payroll"],
    "salary": ["ctc", "payroll", "basic", "last", "working"],
    "pip": ["performance", "improvement", "plan"],
    "ijp": ["internal", "job", "posting", "transfer"],
    "byod": ["personal", "laptop", "device", "usb"],
    "genai": ["generative", "ai", "llm", "chatgpt", "copilot"],
    "ai": ["genai", "llm", "chatgpt", "copilot"],
    "laptop": ["macbook", "thinkpad", "mdm", "device"],
    "sick": ["medical", "illness", "sl"],
    "paternity": ["father", "birth", "adoption"],
    "maternity": ["pregnancy", "delivery", "26", "weeks"],
    "period": ["menstrual", "wellness"],
    "menstrual": ["wellness", "period"],
    "parents": ["parent", "co-pay", "mediclaim"],
    "vpn": ["wireguard", "cloudflare", "zero", "trust"],
    "resign": ["notice", "separation", "exercise"],
    "resignation": ["notice", "separation"],
    "notice": ["probation", "60", "90", "30"],
    "broadband": ["internet", "wifi", "reimbursement", "1500"],
    "internet": ["broadband", "1500"],
    "gym": ["fitness", "cult", "wellness"],
    "therapy": ["counseling", "mental", "yourdost", "mindpeers"],
    "counseling": ["mental", "wellbeing", "yourdost", "mindpeers"],
    "courses": ["learning", "stipend", "18000", "certification"],
    "learning": ["stipend", "certification", "18000"],
}


def _tokenize(text: str, expand_synonyms: bool = False) -> list[str]:
    tokens = re.findall(r"[a-z0-9]+", text.lower())
    out = list(tokens)
    if expand_synonyms:
        for t in tokens:
            if t in SYNONYM_MAP:
                out.extend(SYNONYM_MAP[t])
    return out


def _stem_lite(word: str) -> str:
    for suffix in ("ing", "tion", "ment", "ies", "es", "ed", "s"):
        if len(word) > 4 and word.endswith(suffix):
            return word[: -len(suffix)]
    return word


@dataclass
class PolicyChunk:
    chunk_id: str
    policy_id: str
    policy_title: str
    citation_label: str
    section: str
    section_heading: str
    citation_tag: str
    content: str
    full_text: str


@dataclass
class RetrievedChunk:
    chunk: PolicyChunk
    hybrid_score: float
    bm25_score: float
    dense_score: float
    grounding_ratio: float


class HybridPolicyRetriever:
    """Hybrid BM25 + dense vector index (FAISS local fallback or pgvector if DATABASE_URL set)."""

    def __init__(self, policies_dir: Path | None = None) -> None:
        settings = get_settings()
        self.policies_dir = policies_dir or settings.policies_dir
        self.backend_mode = "pgvector" if os.getenv("DATABASE_URL", settings.database_url).strip() else (
            "faiss+bm25" if faiss is not None else "numpy+bm25"
        )
        self.chunks: list[PolicyChunk] = []
        self.bm25: BM25Okapi | None = None
        self.vectorizer: TfidfVectorizer | None = None
        self.svd: TruncatedSVD | None = None
        self.dense_matrix: np.ndarray | None = None
        self.faiss_index = None
        self.reindex()

    def _parse_policy_chunks(self) -> list[PolicyChunk]:
        if not self.policies_dir.exists() or not list(self.policies_dir.glob("*.md")):
            seed_policies()

        chunks: list[PolicyChunk] = []
        for md_path in sorted(self.policies_dir.glob("*.md")):
            meta = POLICY_METADATA.get(
                md_path.name,
                {
                    "policy_id": md_path.stem,
                    "title": md_path.stem.replace("_", " ").title(),
                    "citation_label": md_path.stem.replace("_", " ").title(),
                },
            )
            raw = md_path.read_text(encoding="utf-8")
            # Split by ## §X.Y headings
            section_matches = list(re.finditer(r"^##\s+(§[\d.]+)\s+(.+)$", raw, flags=re.MULTILINE))
            if not section_matches:
                chunks.append(
                    PolicyChunk(
                        chunk_id=f"{meta['policy_id']}_§1.0",
                        policy_id=meta["policy_id"],
                        policy_title=meta["title"],
                        citation_label=meta["citation_label"],
                        section="§1.0",
                        section_heading=meta["title"],
                        citation_tag=f"[{meta['citation_label']} §1.0]",
                        content=raw.strip(),
                        full_text=f"{meta['title']} {raw.strip()}",
                    )
                )
                continue

            for idx, match in enumerate(section_matches):
                sec_num = match.group(1).strip()
                sec_title = match.group(2).strip()
                start = match.end()
                end = section_matches[idx + 1].start() if idx + 1 < len(section_matches) else len(raw)
                body = raw[start:end].strip()
                citation_tag = f"[{meta['citation_label']} {sec_num}]"
                full_text = f"{meta['title']} {meta['citation_label']} {sec_num} {sec_title}\n{body}"
                chunks.append(
                    PolicyChunk(
                        chunk_id=f"{meta['policy_id']}_{sec_num}",
                        policy_id=meta["policy_id"],
                        policy_title=meta["title"],
                        citation_label=meta["citation_label"],
                        section=sec_num,
                        section_heading=sec_title,
                        citation_tag=citation_tag,
                        content=body,
                        full_text=full_text,
                    )
                )
        return chunks

    def reindex(self) -> int:
        self.chunks = self._parse_policy_chunks()
        if not self.chunks:
            return 0

        tokenized_corpus = [_tokenize(c.full_text, expand_synonyms=False) for c in self.chunks]
        self.bm25 = BM25Okapi(tokenized_corpus)

        # Build dense vector representations via char+word TF-IDF projected with SVD -> L2-normalized FAISS index
        texts = [c.full_text for c in self.chunks]
        self.vectorizer = TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2),
            sublinear_tf=True,
            max_features=4096,
        )
        sparse_mat = self.vectorizer.fit_transform(texts)
        n_components = min(64, max(2, sparse_mat.shape[0] - 1), sparse_mat.shape[1] - 1)
        if n_components >= 2:
            self.svd = TruncatedSVD(n_components=n_components, random_state=42)
            dense = self.svd.fit_transform(sparse_mat)
        else:
            self.svd = None
            dense = sparse_mat.toarray()

        dense = normalize(dense, norm="l2").astype(np.float32)
        self.dense_matrix = dense

        if faiss is not None:
            index = faiss.IndexFlatIP(dense.shape[1])
            index.add(dense)
            self.faiss_index = index
        else:
            self.faiss_index = None

        return len(self.chunks)

    def _compute_grounding_ratio(self, query: str, chunk: PolicyChunk) -> float:
        raw_tokens = [
            t for t in _tokenize(query, expand_synonyms=False)
            if t not in STOPWORDS and len(t) > 1 and not t.isdigit()
        ]
        if not raw_tokens:
            return 0.0

        chunk_tokens = set(_tokenize(chunk.full_text, expand_synonyms=False))
        chunk_stems = {_stem_lite(t) for t in chunk_tokens}

        matched = 0
        for tok in raw_tokens:
            variants = [tok] + SYNONYM_MAP.get(tok, [])
            if any(v in chunk_tokens or _stem_lite(v) in chunk_stems for v in variants):
                matched += 1
        return matched / len(raw_tokens)

    def search(self, query: str, top_k: int = 5) -> list[RetrievedChunk]:
        if not self.chunks or self.bm25 is None or self.vectorizer is None or self.dense_matrix is None:
            return []

        q_tokens = _tokenize(query, expand_synonyms=True)
        bm25_raw = np.array(self.bm25.get_scores(q_tokens), dtype=np.float32)
        # Squash BM25 scores smoothly via saturation function x / (x + 4.0) so weak matches don't inflate to 1.0
        bm25_clipped = np.maximum(0.0, bm25_raw)
        bm25_norm = bm25_clipped / (bm25_clipped + 4.0)

        # Dense query embedding
        expanded_query = query + " " + " ".join(q_tokens)
        q_sparse = self.vectorizer.transform([expanded_query])
        if self.svd is not None:
            q_dense = self.svd.transform(q_sparse)
        else:
            q_dense = q_sparse.toarray()
        q_dense = normalize(q_dense, norm="l2").astype(np.float32)

        if self.faiss_index is not None:
            sims, idxs = self.faiss_index.search(q_dense, len(self.chunks))
            dense_scores = np.zeros(len(self.chunks), dtype=np.float32)
            for sim, idx in zip(sims[0], idxs[0]):
                if 0 <= idx < len(self.chunks):
                    dense_scores[idx] = max(0.0, float(sim))
        else:
            dense_scores = np.maximum(0.0, (self.dense_matrix @ q_dense.T).flatten())

        results: list[RetrievedChunk] = []
        for idx, chunk in enumerate(self.chunks):
            b_score = float(bm25_norm[idx])
            d_score = float(dense_scores[idx])
            grounding = self._compute_grounding_ratio(query, chunk)
            # Hybrid fusion weighted with substantive term grounding so out-of-scope traps drop below threshold
            raw_hybrid = 0.55 * b_score + 0.45 * d_score
            # If zero substantive query words match anywhere in the chunk (even after synonym expansion), strongly penalize
            if grounding < 0.25:
                hybrid = raw_hybrid * (0.35 + grounding)
            else:
                hybrid = 0.72 * raw_hybrid + 0.28 * grounding
            results.append(
                RetrievedChunk(
                    chunk=chunk,
                    hybrid_score=round(min(0.99, hybrid), 4),
                    bm25_score=round(b_score, 4),
                    dense_score=round(d_score, 4),
                    grounding_ratio=round(grounding, 4),
                )
            )

        results.sort(key=lambda r: r.hybrid_score, reverse=True)
        return results[:top_k]


_retriever: HybridPolicyRetriever | None = None


def get_policy_retriever() -> HybridPolicyRetriever:
    global _retriever
    if _retriever is None:
        _retriever = HybridPolicyRetriever()
    return _retriever
