"""
Test script to run the FIRE 2026 Task 1 Agent on the validation or test dataset,
evaluate performance, and write the official competition-formatted submission JSONL file.
"""

import os
import json
import time
from src.agents.fire_task1 import predict_task1, write_submission_jsonl
from src.evaluation.fire_evaluator import FireEvaluator

def load_dataset(file_path: str) -> list:
    if file_path.endswith(".jsonl"):
        data = []
        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    data.append(json.loads(line))
        return data
    else:
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)

def run_test():
    default_val_path = "data/fire_task1_val.json"
    if not os.path.exists(default_val_path):
        default_val_path = "../data/fire_task1_val.json"
        
    import sys
    # Ask the user for the dataset path
    if sys.stdin.isatty():
        val_path = input(f"Enter path to test/validation dataset (.json or .jsonl) [default: {default_val_path}]: ").strip()
    else:
        val_path = os.environ.get("FIRE_TEST_DATA", default_val_path)
        
    if not val_path:
        val_path = default_val_path
        
    print(f"Loading dataset from {val_path}...")
    try:
        val_data = load_dataset(val_path)
    except Exception as e:
        print(f"Error loading dataset: {e}")
        return
        
    print(f"Loaded {len(val_data)} cases.")
    
    # Ask for the output submission file path
    default_out_path = "data/predictions_submission.jsonl"
    if sys.stdin.isatty():
        out_path = input(f"Enter output path for competition submission (.jsonl) [default: {default_out_path}]: ").strip()
    else:
        out_path = os.environ.get("FIRE_SUBMISSION_OUT", default_out_path)
        
    if not out_path:
        out_path = default_out_path

    # Ensure output parent directory exists
    out_dir = os.path.dirname(out_path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    
    pred_data = []
    
    for i, item in enumerate(val_data):
        case_name = item.get("case_name", f"Case {item.get('id', i+1)}")
        print(f"\n[{i+1}/{len(val_data)}] Processing Case: {case_name}")
        print(f"Facts: {item['facts'][:120]}...")
        
        t_start = time.time()
        # Predict using Llama/Qwen/Command-R
        prediction = predict_task1(item["facts"])
        duration = time.time() - t_start
        
        print(f"Time taken: {duration:.2f}s")
        print(f"Predicted sections: {[p['section'] for p in prediction['predictions']]}")
        
        pred_data.append(prediction)
        
    # Write official submission file
    all_predictions_map = {}
    for item, pred in zip(val_data, pred_data):
        doc_id = str(item.get("doc_id", item.get("id", "unknown_id")))
        all_predictions_map[doc_id] = pred["predictions"]
        
    write_submission_jsonl(all_predictions_map, out_path)
    
    # Run evaluation if the dataset has ground truth sections
    has_gold = all("gold_sections" in item for item in val_data)
    if has_gold:
        print("\nGround truth found. Initializing Evaluator for scoring...")
        evaluator = FireEvaluator(embedding_model_name="sentence-transformers/all-MiniLM-L6-v2")
        
        print("Evaluating system performance...")
        results = evaluator.evaluate_system(pred_data, val_data)
        
        print("\n==================================================")
        print("                FIRE 2026 TASK 1 METRICS")
        print("==================================================")
        print(f"Macro F1 (35%):            {results['macro_f1']*100:.2f}%")
        print(f"ROUGE-L (25%):             {results['rouge_l']*100:.2f}%")
        print(f"BLEU (20%):                {results['bleu']*100:.2f}%")
        print(f"Recall@3 (10%):            {results['recall_at_3']*100:.2f}%")
        print(f"Legal Semantic Score (10%): {results['lss']*100:.2f}%")
        print("--------------------------------------------------")
        print(f"COMPOSITE SCORE:           {results['composite_score']*100:.2f}%")
        print("==================================================")
    else:
        print("\nNo ground truth ('gold_sections') detected. Skipping evaluation metrics calculation.")
        print(f"Your submission JSONL is ready at: {out_path}")

if __name__ == "__main__":
    run_test()
