"""
Evaluation framework for FIRE 2026 Task 1.
Computes Macro F1 (35%), ROUGE-L (25%), BLEU (20%), Recall@3 (10%),
and Legal Semantic Score (LSS, 10%).
"""

import os
import json
import numpy as np
import nltk
from nltk.translate.bleu_score import sentence_bleu, SmoothingFunction
from rouge_score import rouge_scorer
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Any

# Ensure nltk packages are downloaded
for r in ['punkt', 'punkt_tab']:
    nltk.download(r, quiet=True)

class FireEvaluator:
    def __init__(self, embedding_model_name: str = "sentence-transformers/multi-qa-mpnet-base-cos-v1"):
        """Initializes the evaluator with necessary NLP scorers and embedding model."""
        self.rouge = rouge_scorer.RougeScorer(["rougeL"], use_stemmer=True)
        self.smoothie = SmoothingFunction().method4
        
        # Load embedding model for Legal Semantic Score (LSS)
        print(f"[FireEvaluator] Loading embedding model: {embedding_model_name}")
        self.embedder = SentenceTransformer(embedding_model_name)

    def compute_macro_f1(self, predictions: List[List[str]], ground_truths: List[List[str]]) -> float:
        """
        Computes the Macro F1 score across all unique predicted and target sections.
        """
        # Get all unique classes (sections)
        all_classes = set()
        for preds in predictions:
            all_classes.update(preds)
        for gts in ground_truths:
            all_classes.update(gts)
            
        if not all_classes:
            return 0.0
            
        f1_scores = []
        for cls in all_classes:
            tp, fp, fn = 0, 0, 0
            for preds, gts in zip(predictions, ground_truths):
                pred_has = cls in preds
                gt_has = cls in gts
                
                if pred_has and gt_has:
                    tp += 1
                elif pred_has and not gt_has:
                    fp += 1
                elif not pred_has and gt_has:
                    fn += 1
            
            precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
            recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
            f1 = (2 * precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0
            f1_scores.append(f1)
            
        return float(np.mean(f1_scores))

    def compute_recall_at_3(self, predictions: List[List[str]], ground_truths: List[List[str]]) -> float:
        """
        Recall@3: Checks if gold section labels appear in the top 3 predicted labels.
        """
        case_recalls = []
        for preds, gts in zip(predictions, ground_truths):
            if not gts:
                continue
            top_3_preds = preds[:3]
            hits = sum(1 for gt in gts if gt in top_3_preds)
            case_recalls.append(hits / len(gts))
        return float(np.mean(case_recalls)) if case_recalls else 0.0

    def compute_rouge_l(self, predictions: List[str], ground_truths: List[str]) -> float:
        """Computes the average ROUGE-L score between reasoning texts."""
        scores = []
        for pred, gt in zip(predictions, ground_truths):
            score = self.rouge.score(gt, pred)["rougeL"].fmeasure
            scores.append(score)
        return float(np.mean(scores)) if scores else 0.0

    def compute_bleu(self, predictions: List[str], ground_truths: List[str]) -> float:
        """Computes the average BLEU score between reasoning texts."""
        scores = []
        for pred, gt in zip(predictions, ground_truths):
            # Tokenize words
            pred_tokens = pred.split()
            gt_tokens = gt.split()
            score = sentence_bleu([gt_tokens], pred_tokens, smoothing_function=self.smoothie)
            scores.append(score)
        return float(np.mean(scores)) if scores else 0.0

    def compute_lss(self, predictions: List[str], ground_truths: List[str]) -> float:
        """
        Legal Semantic Score (LSS): Cosine similarity between reasoning embeddings.
        """
        if not predictions or not ground_truths:
            return 0.0
            
        pred_embeddings = self.embedder.encode(predictions, show_progress_bar=False)
        gt_embeddings = self.embedder.encode(ground_truths, show_progress_bar=False)
        
        similarities = []
        for pred_emb, gt_emb in zip(pred_embeddings, gt_embeddings):
            # Cosine similarity
            dot_product = np.dot(pred_emb, gt_emb)
            norm_a = np.linalg.norm(pred_emb)
            norm_b = np.linalg.norm(gt_emb)
            sim = dot_product / (norm_a * norm_b) if norm_a > 0 and norm_b > 0 else 0.0
            # Clip between 0 and 1
            similarities.append(max(0.0, float(sim)))
            
        return float(np.mean(similarities))

    def evaluate_system(self, pred_data: List[Dict[str, Any]], gold_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Full composite evaluation of prediction outputs.
        """
        pred_sections = []
        gold_sections = []
        pred_reasonings = []
        gold_reasonings = []
        
        # Align data by case ID or index
        for i, gold_item in enumerate(gold_data):
            gold_sections.append(gold_item["gold_sections"])
            gold_reasonings.append(gold_item["gold_reasoning"])
            
            # Find matching prediction
            pred_item = pred_data[i]
            # Extract section names
            preds = [p["section"] for p in pred_item.get("predictions", [])]
            pred_sections.append(preds)
            
            # Join all reasoning sentences
            reasoning = " ".join([p["reasoning"] for p in pred_item.get("predictions", [])])
            pred_reasonings.append(reasoning)

        # Compute separate metrics
        macro_f1 = self.compute_macro_f1(pred_sections, gold_sections)
        recall_at_3 = self.compute_recall_at_3(pred_sections, gold_sections)
        rouge_l = self.compute_rouge_l(pred_reasonings, gold_reasonings)
        bleu = self.compute_bleu(pred_reasonings, gold_reasonings)
        lss = self.compute_lss(pred_reasonings, gold_reasonings)
        
        # Compute composite score
        # 35% Macro F1, 25% ROUGE-L, 20% BLEU, 10% Recall@3, 10% LSS
        composite_score = (
            0.35 * macro_f1 +
            0.25 * rouge_l +
            0.20 * bleu +
            0.10 * recall_at_3 +
            0.10 * lss
        )
        
        return {
            "macro_f1": macro_f1,
            "rouge_l": rouge_l,
            "bleu": bleu,
            "recall_at_3": recall_at_3,
            "lss": lss,
            "composite_score": composite_score
        }
