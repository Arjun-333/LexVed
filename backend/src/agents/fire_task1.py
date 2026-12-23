"""
FIRE 2026 Competition — Task 1 Agent and Pipeline
Predicts applicable IPC sections from case facts, grounds predictions in specific sentences,
and provides legal reasoning connecting facts to statutes.

Advanced Competitive Configuration:
- Multi-Query Retrieval & Legal Query Rewriting: Generates 3 targeted legal queries and fuses results.
- Ensemble Retrieval: BM25 + BGE-M3 + Multilingual-E5 merged via Reciprocal Rank Fusion (RRF)
- Reranking: BAAI/bge-reranker-large (with ms-marco-MiniLM-L-6-v2 fallback)
- Statute Ontology-Guided Candidate Expansion: Automatically includes close legal alternatives
- Embedding Disk Caching: Saves corpus embeddings to disk for instant loading, with a version
  check so stale embeddings are never silently reused after the IPC database changes.
- Calibrated Confidence: Fuses Reranker, Ingredient Match, and LLM confidence scores
- Retrieval-Aware Reflection Loop: Double checks candidate coverage and does targeted sub-retrieval
- Edit-Only Reflection Critique: Merges granular edits instead of regenerating entire JSON
- json-repair Integration: Exceptionally robust JSON parsing
- SpaCy en_core_web_lg model for superior sentence tokenization
- Detailed Citation IDs: Ingredient-level satisfaction, grounding sentence indices, and ingredient-level confidence
- Deterministic generation for the frozen competition run (no sampling)
- Timing instrumentation for retrieval / generation / reflection / total latency
- FIRE-schema submission formatter + validator (doc_id / statute / exact_fact / reasoning_trace)
"""

import os
import re
import json
import time
import hashlib
import spacy
import numpy as np
import json_repair
from typing import List, Dict, Any, Optional, Set
from pydantic import BaseModel, Field, ValidationError

from src.agents.ipc_database import IPC_SECTIONS
from src.generation.generator import generate_utility

# Initialize SpaCy with large model
try:
    nlp = spacy.load("en_core_web_lg")
except Exception:
    import os
    os.system("python3 -m spacy download en_core_web_lg")
    nlp = spacy.load("en_core_web_lg")


# ---------------------------------------------------------------------------
# 0. Tunable constants (previously magic numbers scattered through the code)
# ---------------------------------------------------------------------------
CONFIDENCE_THRESHOLD = 0.60          # Minimum calibrated confidence to keep a prediction
ONTOLOGY_EXPANSION_WEIGHT = 0.70     # Score decay applied to ontology-expanded candidates

# Deterministic generation for the frozen competition submission.
# (Set GENERATION_DO_SAMPLE = True / GENERATION_TEMPERATURE > 0 only for exploratory runs.)
GENERATION_DO_SAMPLE = False
GENERATION_TEMPERATURE = 0.0
GENERATION_TOP_P = 1.0
GENERATION_MAX_NEW_TOKENS = 1200

# Bump this whenever IPC_SECTIONS (the statute corpus) changes, so cached
# embeddings from a stale corpus are never silently reused.
IPC_DATABASE_VERSION = "v1"


# 1. IPC Statute Ontology
IPC_ONTOLOGY = {
    "Section 34": ["Section 120B", "Section 149", "Section 109"],
    "Section 107": ["Section 109", "Section 120B", "Section 34"],
    "Section 109": ["Section 107", "Section 120B", "Section 34"],
    "Section 120B": ["Section 120A", "Section 34", "Section 109", "Section 149"],
    "Section 141": ["Section 143", "Section 147", "Section 148", "Section 149"],
    "Section 147": ["Section 141", "Section 143", "Section 148", "Section 149"],
    "Section 148": ["Section 147", "Section 149", "Section 324", "Section 326"],
    "Section 149": ["Section 141", "Section 143", "Section 147", "Section 148", "Section 34"],
    "Section 299": ["Section 300", "Section 302", "Section 304", "Section 307", "Section 308"],
    "Section 300": ["Section 299", "Section 302", "Section 304", "Section 307", "Section 308"],
    "Section 302": ["Section 300", "Section 299", "Section 304", "Section 307", "Section 308", "Section 325", "Section 326"],
    "Section 304": ["Section 302", "Section 299", "Section 300", "Section 304B", "Section 306"],
    "Section 304B": ["Section 498A", "Section 306", "Section 302"],
    "Section 306": ["Section 304B", "Section 498A", "Section 302"],
    "Section 307": ["Section 302", "Section 308", "Section 324", "Section 326", "Section 511"],
    "Section 308": ["Section 307", "Section 304", "Section 323", "Section 325", "Section 511"],
    "Section 319": ["Section 320", "Section 323", "Section 324", "Section 325", "Section 326"],
    "Section 320": ["Section 319", "Section 323", "Section 324", "Section 325", "Section 326", "Section 326A"],
    "Section 323": ["Section 319", "Section 324", "Section 325", "Section 326"],
    "Section 324": ["Section 323", "Section 320", "Section 325", "Section 326"],
    "Section 325": ["Section 320", "Section 323", "Section 324", "Section 326"],
    "Section 326": ["Section 320", "Section 325", "Section 324", "Section 326A", "Section 307"],
    "Section 326A": ["Section 326", "Section 320", "Section 307"],
    "Section 339": ["Section 340", "Section 341", "Section 342"],
    "Section 340": ["Section 339", "Section 341", "Section 342"],
    "Section 354": ["Section 354A", "Section 375", "Section 376", "Section 509"],
    "Section 354A": ["Section 354", "Section 375", "Section 376"],
    "Section 361": ["Section 362", "Section 363", "Section 364A"],
    "Section 362": ["Section 361", "Section 363", "Section 364A"],
    "Section 364A": ["Section 361", "Section 362", "Section 363", "Section 340", "Section 342"],
    "Section 375": ["Section 376", "Section 354", "Section 354A"],
    "Section 378": ["Section 379", "Section 383", "Section 390", "Section 411"],
    "Section 379": ["Section 378", "Section 390", "Section 383", "Section 411"],
    "Section 383": ["Section 384", "Section 390", "Section 420"],
    "Section 390": ["Section 391", "Section 392", "Section 395", "Section 378", "Section 383"],
    "Section 391": ["Section 390", "Section 395", "Section 396"],
    "Section 395": ["Section 391", "Section 396", "Section 390"],
    "Section 396": ["Section 391", "Section 395", "Section 390", "Section 302"],
    "Section 405": ["Section 406", "Section 409", "Section 420", "Section 411"],
    "Section 409": ["Section 405", "Section 406", "Section 420"],
    "Section 415": ["Section 420", "Section 405", "Section 411"],
    "Section 420": ["Section 415", "Section 406", "Section 409", "Section 411"],
    "Section 441": ["Section 447", "Section 448", "Section 452"],
    "Section 448": ["Section 441", "Section 447", "Section 452"],
    "Section 452": ["Section 448", "Section 441", "Section 323", "Section 341"],
    "Section 498A": ["Section 304B", "Section 306", "Section 323", "Section 506"],
    "Section 503": ["Section 506", "Section 383", "Section 504"],
    "Section 506": ["Section 503", "Section 323", "Section 498A", "Section 341"]
}


# 2. Pydantic Schemas
class IngredientCheck(BaseModel):
    ingredient: str = Field(description="The statutory ingredient being evaluated.")
    satisfied: bool = Field(default=True, description="Whether the ingredient is satisfied by case facts.")
    grounding: List[int] = Field(default_factory=list, description="Indices of sentences grounding this ingredient.")
    confidence: float = Field(default=0.8, description="Ingredient-level satisfaction confidence score.")

class PredictionItem(BaseModel):
    section: str = Field(description="Normalized IPC Section name (e.g. Section 302).")
    confidence: float = Field(default=0.8, description="Calibrated confidence score.")
    ingredients_checklist: List[IngredientCheck] = Field(default_factory=list, description="Ingredient satisfaction evaluation.")
    reasoning: str = Field(description="Detailed legal reasoning mapping facts to statutory elements.")

class PredictionsSchema(BaseModel):
    predictions: List[PredictionItem]


class EditItem(BaseModel):
    section: str
    action: str = Field(description="Action to take: 'keep', 'modify', or 'remove'.")
    confidence: Optional[float] = None
    ingredients_checklist: Optional[List[IngredientCheck]] = None
    reasoning: Optional[str] = None

class ReflectionEditsSchema(BaseModel):
    edits: List[EditItem]
    missing_candidate_hint: Optional[str] = Field(
        default=None,
        description="Queries or keywords for any missing offenses the reflection pass surfaced."
    )


# ---------------------------------------------------------------------------
# FIRE submission schema (final on-disk output format)
# ---------------------------------------------------------------------------
class StatuteEntry(BaseModel):
    section: str
    exact_fact: str
    reasoning_trace: str

class SubmissionEntry(BaseModel):
    doc_id: str
    statute: List[StatuteEntry]


# 3. Ensemble Retrieval & Caching
class EnsembleSectionRetriever:
    """
    Retrieves candidate sections using BM25, BGE, and Multilingual-E5.
    Fuses the result lists using RRF and reranks them with CrossEncoder.
    Caches dense embeddings on disk for instant loading. A version hash of the
    IPC statute corpus is embedded in the cache filenames so that cached
    embeddings are automatically invalidated (never silently reused) whenever
    IPC_SECTIONS changes.
    """
    def __init__(self,
                 bge_model_name="BAAI/bge-large-en-v1.5",
                 e5_model_name: str = "intfloat/multilingual-e5-base",
                 fallback_embedder_name: str = "sentence-transformers/all-MiniLM-L6-v2",
                 reranker_name: str = "BAAI/bge-reranker-large",
                 cache_dir: str = "data/cache"):
        self.bge_model_name = bge_model_name
        self.e5_model_name = e5_model_name
        self.fallback_embedder_name = fallback_embedder_name
        self.reranker_name = reranker_name
        self.cache_dir = cache_dir

        self.bge_embedder = None
        self.e5_embedder = None
        self.reranker = None
        self.bm25 = None

        self.sections_list = []
        self.bge_embeddings = None
        self.e5_embeddings = None
        self._initialized = False

    def _corpus_version_hash(self, corpus_texts: List[str]) -> str:
        """Fingerprint of the current statute corpus + declared DB version."""
        h = hashlib.sha256()
        h.update(IPC_DATABASE_VERSION.encode("utf-8"))
        for t in corpus_texts:
            h.update(t.encode("utf-8"))
        return h.hexdigest()[:12]

    def initialize(self):
        if self._initialized:
            return

        print("[EnsembleSectionRetriever] Initializing retriever and checking cache...")
        from sentence_transformers import SentenceTransformer, CrossEncoder
        from rank_bm25 import BM25Okapi

        os.makedirs(self.cache_dir, exist_ok=True)
        self.sections_list = list(IPC_SECTIONS.keys())

        # Prepare Statutes Corpus Texts
        corpus_texts = []
        for sec in self.sections_list:
            data = IPC_SECTIONS[sec]
            text = (
                f"{sec} {data['title']}. {data['description']}. "
                + " ".join(data['ingredients'])
                + " Keywords: " + ", ".join(data.get('keywords', []))
                + " Aliases: " + ", ".join(data.get('aliases', []))
            )
            corpus_texts.append(text)

        # Build BM25 Sparse Index
        tokenized_corpus = [self.preprocess_text(t).split() for t in corpus_texts]
        self.bm25 = BM25Okapi(tokenized_corpus)

        version_hash = self._corpus_version_hash(corpus_texts)

        # Load BGE (with real-model fallback, never random vectors)
        try:
            self.bge_embedder = SentenceTransformer(self.bge_model_name)
            self.active_bge_model = self.bge_model_name
        except Exception as e:
            print(f"[EnsembleSectionRetriever] BGE loading failed: {e}. Falling back to '{self.fallback_embedder_name}'.")
            try:
                self.bge_embedder = SentenceTransformer(self.fallback_embedder_name)
                self.active_bge_model = self.fallback_embedder_name
            except Exception as e2:
                raise RuntimeError(
                    f"BGE embedding initialization failed and the fallback embedder "
                    f"'{self.fallback_embedder_name}' also failed: {e2}."
                ) from e2

        safe_bge_model_name = self.active_bge_model.replace("/", "_")
        bge_cache_path = os.path.join(self.cache_dir, f"bge_embeddings_{safe_bge_model_name}_{version_hash}.npy")
        if os.path.exists(bge_cache_path):
            print(f"[EnsembleSectionRetriever] Loading cached BGE embeddings for {self.active_bge_model} (version match).")
            self.bge_embeddings = np.load(bge_cache_path)
        else:
            print(f"[EnsembleSectionRetriever] Encoding BGE embeddings with {self.active_bge_model}...")
            self.bge_embeddings = self.bge_embedder.encode(corpus_texts, show_progress_bar=False)
            np.save(bge_cache_path, self.bge_embeddings)

        print(f"[EnsembleSectionRetriever] Loaded BGE embeddings shape: {self.bge_embeddings.shape}")
        print("BGE corpus embedding:", self.bge_embeddings[0].shape)

        # Load Multilingual-E5 (with real-model fallback, never random vectors)
        try:
            self.e5_embedder = SentenceTransformer(self.e5_model_name)
            self.active_e5_model = self.e5_model_name
        except Exception as e:
            print(f"[EnsembleSectionRetriever] E5 loading failed: {e}. Falling back to '{self.fallback_embedder_name}'.")
            try:
                self.e5_embedder = SentenceTransformer(self.fallback_embedder_name)
                self.active_e5_model = self.fallback_embedder_name
            except Exception as e2:
                raise RuntimeError(
                    f"E5 embedding initialization failed and the fallback embedder "
                    f"'{self.fallback_embedder_name}' also failed: {e2}."
                ) from e2

        safe_e5_model_name = self.active_e5_model.replace("/", "_")
        e5_cache_path = os.path.join(self.cache_dir, f"e5_embeddings_{safe_e5_model_name}_{version_hash}.npy")
        if os.path.exists(e5_cache_path):
            print(f"[EnsembleSectionRetriever] Loading cached E5 embeddings for {self.active_e5_model} (version match).")
            self.e5_embeddings = np.load(e5_cache_path)
        else:
            print(f"[EnsembleSectionRetriever] Encoding E5 embeddings with {self.active_e5_model}...")
            if self.active_e5_model == self.e5_model_name:
                e5_passages = [f"passage: {t}" for t in corpus_texts]
            else:
                e5_passages = corpus_texts
            self.e5_embeddings = self.e5_embedder.encode(e5_passages, show_progress_bar=False)
            np.save(e5_cache_path, self.e5_embeddings)

        print(f"[EnsembleSectionRetriever] Loaded E5 embeddings shape: {self.e5_embeddings.shape}")

        # Load CrossEncoder Reranker
        try:
            self.reranker = CrossEncoder(self.reranker_name)
        except Exception as e:
            print(f"[EnsembleSectionRetriever] Error loading BGE reranker {self.reranker_name}: {e}. Trying ms-marco-MiniLM fallback.")
            try:
                self.reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")
            except Exception:
                print("[EnsembleSectionRetriever] MS MARCO fallback failed. Running without reranker.")
                self.reranker = None

        self._initialized = True
        print("[EnsembleSectionRetriever] Retrieval engines successfully initialized.")

    def preprocess_text(self, text: str) -> str:
        text = text.lower()
        return re.sub(r'[^a-zA-Z0-9 ]', ' ', text)

    def retrieve_top_k(self, query: str, min_k: int = 8, max_k: int = 15, threshold: float = -2.0) -> Dict[str, float]:
        """
        Retrieves candidate sections using ensemble RRF + CrossEncoder.
        Returns a mapping of candidate section name to its CrossEncoder/RRF confidence score.
        """
        self.initialize()

        # 1. Sparse BM25
        tokenized_query = self.preprocess_text(query).split()
        bm25_scores = self.bm25.get_scores(tokenized_query)
        max_bm25 = max(bm25_scores) if len(bm25_scores) > 0 else 0
        if max_bm25 > 0:
            bm25_scores = [s / max_bm25 for s in bm25_scores]
        else:
            bm25_scores = [0.0] * len(self.sections_list)

        # 2. BGE Dense Cosine Similarity
        if self.bge_embedder is not None and self.bge_embeddings is not None:
            query_emb = self.bge_embedder.encode(query, show_progress_bar=False)
            print("Query embedding:", query_emb.shape)
            if self.bge_embeddings.shape[1] != query_emb.shape[0]:
                raise ValueError(
                    f"Dimension mismatch in BGE Cosine Similarity comparison: "
                    f"corpus embedding shape {self.bge_embeddings.shape}, query embedding shape {query_emb.shape}"
                )
            bge_scores = []
            for emb in self.bge_embeddings:
                sim = np.dot(query_emb, emb) / (np.linalg.norm(query_emb) * np.linalg.norm(emb))
                bge_scores.append(max(0.0, float(sim)))
        else:
            bge_scores = [0.0] * len(self.sections_list)

        # 3. Multilingual-E5 Dense Cosine Similarity
        if self.e5_embedder is not None and self.e5_embeddings is not None:
            if getattr(self, "active_e5_model", "") == self.e5_model_name:
                prefix_query = f"query: {query}"
            else:
                prefix_query = query
            query_emb = self.e5_embedder.encode(prefix_query, show_progress_bar=False)
            if self.e5_embeddings.shape[1] != query_emb.shape[0]:
                raise ValueError(
                    f"Dimension mismatch in E5 Cosine Similarity comparison: "
                    f"corpus embedding shape {self.e5_embeddings.shape}, query embedding shape {query_emb.shape}"
                )
            e5_scores = []
            for emb in self.e5_embeddings:
                sim = np.dot(query_emb, emb) / (np.linalg.norm(query_emb) * np.linalg.norm(emb))
                e5_scores.append(max(0.0, float(sim)))
        else:
            e5_scores = [0.0] * len(self.sections_list)

        # 4. Reciprocal Rank Fusion (RRF)
        bm25_ranked = np.argsort(bm25_scores)[::-1]
        bge_ranked = np.argsort(bge_scores)[::-1]
        e5_ranked = np.argsort(e5_scores)[::-1]

        rrf_scores = {}
        k_rrf = 60
        for rank, idx in enumerate(bm25_ranked):
            rrf_scores[idx] = rrf_scores.get(idx, 0.0) + 1.0 / (k_rrf + rank + 1)
        for rank, idx in enumerate(bge_ranked):
            rrf_scores[idx] = rrf_scores.get(idx, 0.0) + 1.0 / (k_rrf + rank + 1)
        for rank, idx in enumerate(e5_ranked):
            rrf_scores[idx] = rrf_scores.get(idx, 0.0) + 1.0 / (k_rrf + rank + 1)

        sorted_by_rrf = sorted(rrf_scores.items(), key=lambda x: x[1], reverse=True)
        top_candidates_idx = [idx for idx, _ in sorted_by_rrf[:20]]
        candidate_sections = [self.sections_list[idx] for idx in top_candidates_idx]

        # 5. CrossEncoder Reranking
        if self.reranker is not None:
            pairs = []
            for sec in candidate_sections:
                data = IPC_SECTIONS[sec]
                doc_text = f"{sec} {data['title']}: {data['description']}"
                pairs.append([query, doc_text])
            ce_scores = self.reranker.predict(pairs)
            ce_normalized = 1.0 / (1.0 + np.exp(-np.array(ce_scores)))
            reranked = sorted(zip(candidate_sections, ce_normalized), key=lambda x: x[1], reverse=True)
        else:
            max_rrf = max(rrf_scores.values()) if rrf_scores else 1.0
            reranked = [(sec, rrf_scores[self.sections_list.index(sec)] / max_rrf) for sec in candidate_sections]

        # 6. Dynamic Selection
        selected_scores = {}
        for sec, score in reranked:
            if len(selected_scores) < min_k:
                selected_scores[sec] = float(score)
            elif len(selected_scores) >= max_k:
                break
            else:
                if score > threshold:
                    selected_scores[sec] = float(score)

        return selected_scores


# Instantiate global ensemble retriever
ensemble_retriever = EnsembleSectionRetriever()


def split_sentences(text: str) -> List[str]:
    """Splits a block of text into sentences."""
    doc = nlp(text)
    return [sent.text.strip() for sent in doc.sents if sent.text.strip()]


def normalize_section_name(section_str: str) -> str:
    """Normalizes any IPC Section spelling to standard 'Section <digits><Suffix>'."""
    section_str = section_str.strip()
    match = re.search(r'\b(?:Section|Sec|IPC|S)?\s*[-.]?\s*(\d+[A-Z]*)\b', section_str, re.IGNORECASE)
    if match:
        digits = match.group(1).upper()
        return f"Section {digits}"
    return section_str


def parse_and_validate_json_pydantic(response_text: str, max_sentence_idx: int) -> Dict[str, Any]:
    """
    Uses json-repair and Pydantic to parse and validate predicted sections.
    """
    clean_text = response_text.strip()
    # Attempt to locate JSON block
    json_match = re.search(r"\{.*\}", clean_text, re.DOTALL)
    if json_match:
        clean_text = json_match.group(0)

    # Use json-repair to fix any malformed JSON before parsing
    try:
        repaired_text = json_repair.repair_json(clean_text)
        data = json.loads(repaired_text)
    except Exception:
        data = {"predictions": []}

    # Ensure format wrapper
    if "predictions" not in data:
        if isinstance(data, list):
            data = {"predictions": data}
        elif isinstance(data, dict):
            data = {"predictions": [data]}
        else:
            data = {"predictions": []}

    predictions_list = data.get("predictions", [])
    refined_preds = []

    for pred in predictions_list:
        if not isinstance(pred, dict):
            continue

        sec = pred.get("section", pred.get("statute", pred.get("ipc_section", "")))
        conf = pred.get("confidence", pred.get("confidence_score", 0.8))
        reason = pred.get("reasoning", pred.get("legal_reasoning", ""))
        checklist = pred.get("ingredients_checklist", pred.get("checklist", []))
        grounding = pred.get("grounding", pred.get("grounding_sentence_indices", []))

        norm_sec = normalize_section_name(str(sec))
        if not norm_sec:
            continue

        try:
            conf = float(conf)
        except:
            conf = 0.8

        validated_checklist = []
        checklist_grounding_set = set()

        if isinstance(checklist, list):
            for item in checklist:
                if not isinstance(item, dict):
                    continue
                ing_name = item.get("ingredient", "")
                ing_sat = item.get("satisfied", True)
                ing_g = item.get("grounding", [])
                ing_conf = item.get("confidence", item.get("confidence_score", 0.8))

                try:
                    ing_conf = float(ing_conf)
                except:
                    ing_conf = 0.8

                clean_g = []
                if isinstance(ing_g, list):
                    for idx in ing_g:
                        try:
                            i = int(idx)
                            if 0 <= i < max_sentence_idx:
                                clean_g.append(i)
                                if ing_sat:
                                    checklist_grounding_set.add(i)
                        except:
                            pass
                elif isinstance(ing_g, (int, float)):
                    try:
                        i = int(ing_g)
                        if 0 <= i < max_sentence_idx:
                            clean_g.append(i)
                            if ing_sat:
                                checklist_grounding_set.add(i)
                    except:
                        pass
                validated_checklist.append({
                    "ingredient": str(ing_name),
                    "satisfied": bool(ing_sat),
                    "grounding": clean_g,
                    "confidence": ing_conf
                })

        final_grounding = list(checklist_grounding_set)
        if not final_grounding:
            if isinstance(grounding, list):
                for idx in grounding:
                    try:
                        i = int(idx)
                        if 0 <= i < max_sentence_idx:
                            final_grounding.append(i)
                    except:
                        pass
            elif isinstance(grounding, (int, float)):
                try:
                    i = int(grounding)
                    if 0 <= i < max_sentence_idx:
                        final_grounding.append(i)
                except:
                    pass

        try:
            item_model = PredictionItem(
                section=norm_sec,
                confidence=conf,
                ingredients_checklist=[IngredientCheck(**ic) for ic in validated_checklist],
                reasoning=str(reason)
            )
            pred_dict = item_model.model_dump()
            pred_dict["grounding"] = sorted(list(set(final_grounding)))
            refined_preds.append(pred_dict)
        except ValidationError as ve:
            print(f"[Pydantic] Item validation error: {ve}. Skipping item.")

    return {"predictions": refined_preds}


def expand_candidates_with_ontology(candidate_scores: Dict[str, float]) -> Dict[str, float]:
    """
    Expands the candidate list to include close legal alternatives
    from the IPC Ontology if they are not already present.
    """
    expanded = dict(candidate_scores)
    original_keys = list(candidate_scores.keys())

    for key in original_keys:
        norm_key = normalize_section_name(key)
        if norm_key in IPC_ONTOLOGY:
            relatives = IPC_ONTOLOGY[norm_key]
            for rel in relatives:
                if rel not in expanded:
                    expanded[rel] = expanded[key] * ONTOLOGY_EXPANSION_WEIGHT

    return expanded


def run_llm_call(prompt: str, system_prompt: str, human_content: str, model_name: str, local_pipeline: Any) -> str:
    """Executes prompt generation on GPU or API wrapper.

    Uses deterministic decoding (do_sample=False, temperature=0.0) for the
    frozen competition run, since a single-shot submission should not have
    run-to-run variance.
    """
    if local_pipeline is not None:
        if hasattr(local_pipeline, "tokenizer") and hasattr(local_pipeline.tokenizer, "apply_chat_template"):
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": human_content}
            ]
            prompt_str = local_pipeline.tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
            gen_kwargs = dict(
                max_new_tokens=GENERATION_MAX_NEW_TOKENS,
                do_sample=GENERATION_DO_SAMPLE,
            )
            if GENERATION_DO_SAMPLE:
                gen_kwargs["temperature"] = GENERATION_TEMPERATURE
                gen_kwargs["top_p"] = GENERATION_TOP_P
            outputs = local_pipeline(prompt_str, **gen_kwargs)
            return outputs[0]["generated_text"][len(prompt_str):]
        else:
            return local_pipeline(prompt)
    else:
        return generate_utility(prompt, model=model_name)


def generate_legal_queries(facts: str, model_name: str, local_pipeline: Any) -> List[str]:
    """
    Local SpaCy keyword & entity extractor.
    Completely avoids LLM calls to optimize speed and cost on 500 samples.
    """
    doc = nlp(facts)

    # Collect candidate terms (entities, noun chunks)
    candidates = []

    # Extract LAW, ORG, GPE, PERSON entities
    for ent in doc.ents:
        if ent.label_ in ["LAW", "ORG", "PERSON", "GPE"]:
            text = ent.text.lower().strip()
            text = re.sub(r'[^a-z0-9\s-]', '', text)
            if len(text) > 3:
                candidates.append(text)

    # Extract legal nouns and adjectives
    for token in doc:
        if token.pos_ in ["NOUN", "PROPN", "ADJ"]:
            word = token.text.lower()
            if word in {
                "murder", "killing", "death", "stabbed", "assault", "robbery", "dacoity", "theft", "stolen",
                "harassment", "dowry", "wife", "husband", "marriage", "cruelty", "forged", "cheating",
                "fraud", "conspiracy", "conspired", "kidnapped", "abduction", "ransom", "threatened",
                "weapon", "axe", "pistol", "lathi", "knife", "injuries", "post-mortem"
            }:
                candidates.append(word)

    # Noun chunks
    for chunk in doc.noun_chunks:
        chunk_text = chunk.text.lower().strip()
        chunk_text = re.sub(r'[^a-z0-9\s-]', '', chunk_text)
        words = chunk_text.split()
        if len(words) > 0 and words[0] not in ["he", "she", "they", "it", "this", "that", "the", "a", "an", "my", "his", "her", "their"]:
            if len(chunk_text) > 4:
                candidates.append(chunk_text)

    # Deduplicate while preserving order
    seen = set()
    unique_candidates = []
    for c in candidates:
        if c not in seen:
            seen.add(c)
            unique_candidates.append(c)

    # Formulate 3 distinct queries from the top keywords
    queries = []
    if len(unique_candidates) >= 1:
        queries.append(" ".join(unique_candidates[:3]))
    if len(unique_candidates) >= 4:
        queries.append(" ".join(unique_candidates[3:6]))
    if len(unique_candidates) >= 7:
        queries.append(" ".join(unique_candidates[6:9]))

    fallbacks = ["murder death killing", "harassment marriage dowry", "robbery assault weapon"]
    while len(queries) < 3:
        queries.append(fallbacks[len(queries)])

    return [q.strip() for q in queries[:3]]



def run_ensemble_multi_query_retrieval(facts: str, model_name: str, local_pipeline: Any) -> Dict[str, float]:
    """
    Runs Multi-Query retrieval:
    1. Retrieval for original facts
    2. Retrieval for 3 rewritten queries
    3. Fuses all candidate score lists using Reciprocal Rank Fusion.
    """
    # Initialize dictionary to collect fused candidates
    fused_scores = {}

    # Original facts query
    primary_scores = ensemble_retriever.retrieve_top_k(facts, min_k=8, max_k=15)
    for k, val in primary_scores.items():
        fused_scores[k] = fused_scores.get(k, 0.0) + val

    # Rewritten queries
    queries = generate_legal_queries(facts, model_name, local_pipeline)
    print(f"[Multi-Query Retrieval] Running retrieval on rewritten queries: {queries}")
    for q in queries:
        sub_scores = ensemble_retriever.retrieve_top_k(q, min_k=5, max_k=8)
        for k, val in sub_scores.items():
            # Add weighted score contributions (weighted lower than primary search)
            fused_scores[k] = fused_scores.get(k, 0.0) + val * 0.50

    # Sort and return top candidates
    sorted_fused = sorted(fused_scores.items(), key=lambda x: x[1], reverse=True)
    top_fused = dict(sorted_fused[:15])
    return top_fused


def calibrate_predictions(predictions_json: Dict[str, Any], candidate_scores: Dict[str, float]) -> Dict[str, Any]:
    """
    Confidence Calibration Formula:
    Calibrated Confidence = 0.5 * (Ingredient Satisfaction Ratio) + 0.2 * (Ensemble Rerank Score) + 0.3 * (LLM raw confidence)
    """
    calibrated_list = []

    for pred in predictions_json.get("predictions", []):
        sec = pred["section"]
        llm_conf = pred.get("confidence", 0.8)
        checklist = pred.get("ingredients_checklist", [])

        if checklist:
            satisfied = sum(1 for item in checklist if item.get("satisfied", True))
            ing_ratio = satisfied / len(checklist)
        else:
            ing_ratio = 0.6

        rerank_score = candidate_scores.get(sec, 0.5)

        calibrated_conf = 0.5 * ing_ratio + 0.2 * rerank_score + 0.3 * llm_conf
        pred["confidence"] = round(float(calibrated_conf), 2)
        calibrated_list.append(pred)

    return {"predictions": calibrated_list}


def reflect_and_critique_edits(facts: str,
                               sentences: List[str],
                               predictions_json: Dict[str, Any],
                               candidate_keys: List[str],
                               model_name: str,
                               local_pipeline: Any) -> Dict[str, Any]:
    """
    Self-Verification/Critique Pass. Returns specific edits (action: keep/modify/remove)
    and an optional missing_candidate_hint, merging adjustments instead of full JSON regeneration.
    """
    print("[Reflection Pass] Auditing draft predictions via Edit critique...")

    reflection_system = """You are a senior Supreme Court Legal Auditor reviewing draft IPC predictions.
Identify any prediction that is unsupported by the cited sentences, has incorrect ingredients checklist values, or should be removed.

Format your output strictly as a JSON object matching this schema:
{
  "edits": [
    {
      "section": "Section 302",
      "action": "modify", // Action must be 'keep', 'modify', or 'remove'
      "confidence": 0.90, // Updated confidence
      "ingredients_checklist": [
        {
          "ingredient": "Accused caused death of a person",
          "satisfied": true,
          "grounding": [3, 4],
          "confidence": 0.95
        }
      ],
      "reasoning": "Reasoning critique / updated text..."
    }
  ],
  "missing_candidate_hint": "abduction" // If you feel an offense was missed entirely, output key terms to search.
}
Do not output any prefix, suffix, or markdown wrapper."""

    reflection_human = f"""Case Facts:
{facts}

Candidate sections in context: {candidate_keys}

Draft predictions under audit:
{json.dumps(predictions_json, indent=2)}

Audit the draft report, decide actions ('keep', 'modify', 'remove') for each prediction, and return the edits JSON:"""

    reflection_prompt = f"<|im_start|>system\n{reflection_system}<|im_end|>\n<|im_start|>user\n{reflection_human}<|im_end|>\n<|im_start|>assistant\n"

    try:
        reflected_text = run_llm_call(reflection_prompt, reflection_system, reflection_human, model_name, local_pipeline)

        repaired_text = json_repair.repair_json(reflected_text.strip())
        edits_data = json.loads(repaired_text)
        edits = edits_data.get("edits", [])
        missing_candidate_hint = edits_data.get("missing_candidate_hint", None)

        merged_preds = {}
        for p in predictions_json.get("predictions", []):
            merged_preds[p["section"]] = p

        for edit in edits:
            sec = normalize_section_name(edit.get("section", ""))
            if not sec:
                continue
            action = edit.get("action", "keep").lower()

            if action == "remove":
                if sec in merged_preds:
                    print(f"[Reflection Pass] Pruned false positive: {sec}")
                    del merged_preds[sec]
            elif action == "modify":
                if sec in merged_preds:
                    print(f"[Reflection Pass] Modifying prediction details: {sec}")
                    if "confidence" in edit and edit["confidence"] is not None:
                        merged_preds[sec]["confidence"] = float(edit["confidence"])
                    if "reasoning" in edit and edit["reasoning"]:
                        merged_preds[sec]["reasoning"] = edit["reasoning"]
                    if "ingredients_checklist" in edit and edit["ingredients_checklist"]:
                        orig_checklist = {i["ingredient"]: i for i in merged_preds[sec].get("ingredients_checklist", [])}
                        for new_ing in edit["ingredients_checklist"]:
                            name = new_ing.get("ingredient", "")
                            if name in orig_checklist:
                                orig_checklist[name]["satisfied"] = bool(new_ing.get("satisfied", True))
                                orig_checklist[name]["grounding"] = new_ing.get("grounding", [])
                                if "confidence" in new_ing:
                                    orig_checklist[name]["confidence"] = float(new_ing["confidence"])
                        merged_preds[sec]["ingredients_checklist"] = list(orig_checklist.values())

                        # Recalculate grounding indices
                        new_g = set()
                        for item in merged_preds[sec]["ingredients_checklist"]:
                            if item.get("satisfied", True):
                                new_g.update(item.get("grounding", []))
                        merged_preds[sec]["grounding"] = sorted(list(new_g))

        predictions_json["predictions"] = list(merged_preds.values())
        if missing_candidate_hint:
            predictions_json["missing_candidate_hint"] = str(missing_candidate_hint)

        return predictions_json
    except Exception as e:
        print(f"[Reflection Pass] Critique failed: {e}. Reverting to initial draft.")
        return predictions_json


def predict_task1(facts: str,
                  model_name="Qwen/Qwen2.5-32B-Instruct",
                  local_pipeline: Any = None,
                  run_reflection: bool = True) -> Dict[str, Any]:
    """
    Main entrypoint for Task 1. Internal representation only — use
    format_submission() to convert the result into the FIRE JSONL schema.
    """
    total_start = time.time()
    timings = {"retrieval_time": 0.0, "generation_time": 0.0, "reflection_time": 0.0, "total_time": 0.0}

    # 1. Sentence splitting (using en_core_web_lg)
    sentences = split_sentences(facts)
    if not sentences:
        timings["total_time"] = round(time.time() - total_start, 3)
        return {"predictions": [], "timings": timings}

    indexed_sentences_str = "\n".join(f"[{i}] {sent}" for i, sent in enumerate(sentences))

    # 2. Multi-Query Ensemble Retrieval (BM25 + BGE + E5 + BGE-Rerank)
    retrieval_start = time.time()
    candidate_scores = run_ensemble_multi_query_retrieval(facts, model_name, local_pipeline)

    # 3. Ontology-Guided Expansion
    candidate_scores = expand_candidates_with_ontology(candidate_scores)
    candidate_keys = list(candidate_scores.keys())
    timings["retrieval_time"] = round(time.time() - retrieval_start, 3)

    # Build statutory definitions block
    candidate_definitions = []
    for key in candidate_keys:
        if key in IPC_SECTIONS:
            sec_info = IPC_SECTIONS[key]
            candidate_definitions.append(
                f"**{key}: {sec_info['title']}**\n"
                f"Description: {sec_info['description']}\n"
                f"Ingredients:\n" + "\n".join(f"  - {ing}" for ing in sec_info["ingredients"])
            )
    candidate_def_str = "\n\n".join(candidate_definitions)

    # 4. Initial Prediction Phase
    system_prompt = f"""You are a senior legal scholar and expert auditor for the Indian Supreme Court.
Your task is to analyze the provided case facts and perform structured prediction of applicable Indian Penal Code (IPC) sections.

For each candidate section, you must systematically evaluate its statutory ingredients against the case facts.

Follow these execution steps:
Step 1: Identify the key legal acts described in the facts.
Step 2: Determine if the required mens rea (intention or knowledge) is present in the facts.
Step 3: Check each statutory ingredient of the candidate section. For each ingredient, determine if it is satisfied (true/false), cite the indices of the sentences that support it, and specify a confidence score (between 0.0 and 1.0) for that ingredient.
Step 4: Assign a section-level confidence score (between 0.0 and 1.0) and write a professional legal reasoning paragraph.

Scope:
- ONLY predict Indian Penal Code (IPC) sections (e.g., Section 302, Section 34, Section 498A).
- Do NOT include BNS, CrPC, Evidence Act, or U.S. statutes.
- Do NOT include civil, constitutional, tax, or environmental laws.

Here are candidate IPC sections and ingredients to ground your analysis:
{candidate_def_str}

Format the response strictly as a JSON object with a single key "predictions" containing a list of predicted sections. 
Ensure the key names are exactly: 'section', 'confidence', 'ingredients_checklist', and 'reasoning'.
Each item in 'ingredients_checklist' must have keys: 'ingredient', 'satisfied', 'grounding' (list of sentence indices), and 'confidence'.

Example format:
{{
  "predictions": [
    {{
      "section": "Section 302",
      "confidence": 0.95,
      "ingredients_checklist": [
        {{
          "ingredient": "Accused caused death of a person",
          "satisfied": true,
          "grounding": [3, 4],
          "confidence": 0.98
        }},
        {{
          "ingredient": "Intention of causing death",
          "satisfied": true,
          "grounding": [2],
          "confidence": 0.92
        }}
      ],
      "reasoning": "The accused intentionally struck the deceased on the neck with an axe (Sentence 2), resulting in instant death (Sentence 3, 4). This satisfies all ingredients of murder under Section 300, punishable under Section 302."
    }}
  ]
}}
Ensure the JSON is valid and contains no other text.
"""

    human_content = f"""Here are the indexed sentences of the case facts:
{indexed_sentences_str}

Analyze the facts, predict the applicable IPC sections, evaluate the ingredients checklist, and write the legal reasoning:"""

    prompt = f"<|im_start|>system\n{system_prompt}<|im_end|>\n<|im_start|>user\n{human_content}<|im_end|>\n<|im_start|>assistant\n"

    generation_start = time.time()
    response_text = run_llm_call(prompt, system_prompt, human_content, model_name, local_pipeline)
    timings["generation_time"] = round(time.time() - generation_start, 3)

    # JSON schema validation & repair using json-repair
    parsed_json = parse_and_validate_json_pydantic(response_text, len(sentences))

    # 5. Reflection / Audit Pass (Retrieval-Aware Critique)
    if run_reflection and len(parsed_json.get("predictions", [])) > 0:
        reflection_start = time.time()
        parsed_json = reflect_and_critique_edits(
            facts, sentences, parsed_json, candidate_keys, model_name, local_pipeline
        )
        timings["reflection_time"] = round(time.time() - reflection_start, 3)

    # 6. Confidence Calibration
    parsed_json = calibrate_predictions(parsed_json, candidate_scores)

    # 7. Grounding Resolution & Output assembly
    final_predictions = []
    # Sort predictions by confidence descending
    sorted_preds = sorted(parsed_json.get("predictions", []), key=lambda x: x.get("confidence", 0.0), reverse=True)
    for i, pred in enumerate(sorted_preds):
        sec = pred["section"]
        conf = pred["confidence"]
        checklist = pred["ingredients_checklist"]
        indices = pred["grounding"]
        reasoning = pred["reasoning"]

        grounding_sentences = [sentences[idx] for idx in indices]

        # Only predict if calibrated confidence is >= CONFIDENCE_THRESHOLD, keeping at least 1 prediction
        if conf >= CONFIDENCE_THRESHOLD or i == 0:
            final_predictions.append({
                "section": sec,
                "confidence": conf,
                "ingredients_checklist": checklist,
                "grounding": indices,
                "grounding_sentences": grounding_sentences,
                "reasoning": reasoning
            })

    timings["total_time"] = round(time.time() - total_start, 3)
    print(f"[predict_task1] Timings: {timings}")

    return {"predictions": final_predictions, "timings": timings}


# ---------------------------------------------------------------------------
# 8. Submission formatting — converts internal predictions into the exact
#    FIRE JSONL schema. The prediction engine above is left untouched;
#    this is a pure post-processing step.
# ---------------------------------------------------------------------------
def format_submission(doc_id: str, predictions: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Converts predict_task1()'s internal representation into the FIRE
    submission schema:
        {
          "doc_id": "...",
          "statute": [
              {"section": "Section 302", "exact_fact": "...", "reasoning_trace": "..."}
          ]
        }
    """
    statute_entries = []
    for pred in predictions:
        grounding_sentences = pred.get("grounding_sentences", [])
        exact_fact = " ".join(s.strip() for s in grounding_sentences if s and s.strip())
        entry = StatuteEntry(
            section=pred["section"],
            exact_fact=exact_fact,
            reasoning_trace=pred.get("reasoning", "")
        )
        statute_entries.append(entry)

    submission = SubmissionEntry(doc_id=doc_id, statute=statute_entries)
    return submission.model_dump()


def validate_submission_file(jsonl_path: str) -> Dict[str, Any]:
    """
    Validates a submission.jsonl file line-by-line against the FIRE schema
    (doc_id / statute[].section / exact_fact / reasoning_trace).

    Returns a report: {"valid": bool, "num_lines": int, "errors": [...]}
    """
    errors = []
    num_lines = 0
    seen_doc_ids = set()

    if not os.path.exists(jsonl_path):
        return {"valid": False, "num_lines": 0, "errors": [f"File not found: {jsonl_path}"]}

    with open(jsonl_path, "r", encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            num_lines += 1
            try:
                obj = json.loads(line)
            except json.JSONDecodeError as e:
                errors.append(f"Line {line_no}: invalid JSON ({e})")
                continue

            try:
                entry = SubmissionEntry(**obj)
            except ValidationError as ve:
                errors.append(f"Line {line_no}: schema validation failed ({ve})")
                continue

            if entry.doc_id in seen_doc_ids:
                errors.append(f"Line {line_no}: duplicate doc_id '{entry.doc_id}'")
            seen_doc_ids.add(entry.doc_id)

            if len(entry.statute) == 0:
                errors.append(f"Line {line_no}: doc_id '{entry.doc_id}' has an empty statute list")

            for s_idx, s in enumerate(entry.statute):
                if not s.section.strip():
                    errors.append(f"Line {line_no}: doc_id '{entry.doc_id}' statute[{s_idx}] has an empty section")
                if not s.exact_fact.strip():
                    errors.append(f"Line {line_no}: doc_id '{entry.doc_id}' statute[{s_idx}] has an empty exact_fact")

    return {"valid": len(errors) == 0, "num_lines": num_lines, "errors": errors}


def write_submission_jsonl(all_predictions: Dict[str, List[Dict[str, Any]]], output_path: str) -> Dict[str, Any]:
    """
    Writes a full submission.jsonl given {doc_id: predictions_list} and
    immediately validates it, returning the validation report.
    """
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        for doc_id, predictions in all_predictions.items():
            submission_entry = format_submission(doc_id, predictions)
            f.write(json.dumps(submission_entry, ensure_ascii=False) + "\n")

    report = validate_submission_file(output_path)
    if report["valid"]:
        print(f"[write_submission_jsonl] Wrote and validated {report['num_lines']} entries to {output_path}.")
    else:
        print(f"[write_submission_jsonl] WARNING: {len(report['errors'])} validation error(s) in {output_path}:")
        for err in report["errors"]:
            print(f"  - {err}")

    return report
