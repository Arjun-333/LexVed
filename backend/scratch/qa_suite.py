import urllib.request
import json
import time
import sys

BASE_URL = "http://127.0.0.1:5000"

def log_header(title):
    print("\n" + "=" * 75)
    print(f"  {title}")
    print("=" * 75)

def get_auth_token():
    url = f"{BASE_URL}/api/auth/login"
    data = json.dumps({"username": "admin", "password": "lexved@admin"}).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req) as resp:
        res = json.loads(resp.read().decode("utf-8"))
        return res["token"]

def stream_chat(query, token, agentic=False, history=None):
    url = f"{BASE_URL}/api/chat"
    payload = {
        "message": query,
        "agentic": agentic,
        "history": history or []
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={
        "Content-Type": "application/json",
        "Authorization": f"Bearer {token}"
    })
    
    start_time = time.time()
    thoughts = []
    content_chunks = []
    citations = []
    metrics = {}
    
    with urllib.request.urlopen(req, timeout=120) as resp:
        for line in resp:
            line_str = line.decode("utf-8").strip()
            if not line_str:
                continue
            try:
                parsed = json.loads(line_str)
                t = parsed.get("type")
                if t == "agent_thought":
                    thoughts.append(parsed.get("text", ""))
                elif t == "content":
                    content_chunks.append(parsed.get("text", ""))
                elif t == "citation":
                    citations.append(parsed.get("data", {}))
                elif t == "metrics":
                    metrics = parsed.get("data", {})
                elif t == "done":
                    break
            except Exception:
                pass
                
    elapsed = time.time() - start_time
    full_answer = "".join(content_chunks).strip()
    return {
        "answer": full_answer,
        "thoughts": thoughts,
        "citations": citations,
        "metrics": metrics,
        "elapsed": elapsed
    }

def run_qa_suite():
    log_header("LEXVED QA TEST SUITE: RETRIEVAL, SYNTHESIS & AGENTIC TESTING")
    
    # --- PHASE 0: AUTHENTICATION ---
    print("\n[Phase 0] Testing Authentication & Authorization...")
    try:
        token = get_auth_token()
        print("  ✅ Token successfully acquired for user 'admin'")
    except Exception as e:
        print(f"  ❌ Authentication failed: {e}")
        return

    test_results = []

    # --- TEST 1: CRIMINAL STATUTORY RAG ---
    log_header("TEST 1: Criminal Law - Section 138 NI Act (Guarantor Liability)")
    q1 = "Can a criminal complaint under Section 138 of the Negotiable Instruments Act be maintained against a guarantor who issues a cheque solely to secure the debt of the principal debtor?"
    print(f"Query: {q1}\nMode: Universal (Fixed RAG)")
    
    res1 = stream_chat(q1, token, agentic=False)
    print(f"\n--- Latency: {res1['elapsed']:.2f}s ---")
    print(f"--- Thoughts ({len(res1['thoughts'])}): ---")
    for t in res1["thoughts"]:
        print(f"  • {t}")
    print(f"\n--- Answer Preview ({len(res1['answer'])} chars) ---")
    print(res1["answer"][:400] + ("..." if len(res1["answer"]) > 400 else ""))
    print(f"\n--- Citations Found: {len(res1['citations'])} ---")
    for c in res1["citations"][:3]:
        print(f"  📄 Document: {c.get('filename')} | Page: {c.get('page')}")

    # QA Verification criteria
    ans1_lower = res1["answer"].lower()
    has_yes = any(w in ans1_lower for w in ["yes", "maintained", "liable", "liability"])
    has_guarantor = "guarantor" in ans1_lower
    passed1 = has_yes and has_guarantor and len(res1["answer"]) > 50
    test_results.append(("Test 1: Section 138 NI Act Guarantor", passed1, f"Length: {len(res1['answer'])} chars, Latency: {res1['elapsed']:.1f}s"))

    # --- TEST 2: CIVIL LAW CONSTITUTIONAL / SERVICE LAW ---
    log_header("TEST 2: Civil / Service Law - Compassionate Appointment & Family Benefit Scheme")
    q2 = "Does the introduction of a Family Benefit Scheme by an employer completely extinguish a dependent's right to claim compassionate appointment?"
    print(f"Query: {q2}\nMode: Universal (Fixed RAG)")
    
    res2 = stream_chat(q2, token, agentic=False)
    print(f"\n--- Latency: {res2['elapsed']:.2f}s ---")
    print(f"--- Thoughts ({len(res2['thoughts'])}): ---")
    for t in res2["thoughts"]:
        print(f"  • {t}")
    print(f"\n--- Answer Preview ({len(res2['answer'])} chars) ---")
    print(res2["answer"][:400] + ("..." if len(res2["answer"]) > 400 else ""))
    print(f"\n--- Citations Found: {len(res2['citations'])} ---")
    for c in res2["citations"][:3]:
        print(f"  📄 Document: {c.get('filename')} | Page: {c.get('page')}")

    ans2_lower = res2["answer"].lower()
    has_no = any(w in ans2_lower for w in ["no", "does not extinguish", "cannot replace", "still consider", "entitled"])
    has_compassionate = "compassionate" in ans2_lower
    passed2 = has_no and has_compassionate and len(res2["answer"]) > 50
    test_results.append(("Test 2: Compassionate Appointment & Benefit Scheme", passed2, f"Length: {len(res2['answer'])} chars, Latency: {res2['elapsed']:.1f}s"))

    # --- TEST 3: MULTI-TURN CONTEXT PERSISTENCE ---
    log_header("TEST 3: Multi-Turn Conversation & Query Condensation")
    history = [
        {"question": q1, "answer": res1["answer"]}
    ]
    q3 = "What are the essential defenses or statutory requirements that a complainant must satisfy before filing this complaint?"
    print(f"Follow-up Query: {q3}\nContext: Prior conversation regarding Section 138 NI Act")
    
    res3 = stream_chat(q3, token, agentic=False, history=history)
    print(f"\n--- Latency: {res3['elapsed']:.2f}s ---")
    print(f"--- Thoughts ({len(res3['thoughts'])}): ---")
    for t in res3["thoughts"]:
        print(f"  • {t}")
    print(f"\n--- Answer Preview ({len(res3['answer'])} chars) ---")
    print(res3["answer"][:400] + ("..." if len(res3["answer"]) > 400 else ""))

    ans3_lower = res3["answer"].lower()
    has_notice_or_cheque = any(w in ans3_lower for w in ["notice", "cheque", "dishonour", "statutory", "demand", "bank"])
    passed3 = has_notice_or_cheque and len(res3["answer"]) > 50
    test_results.append(("Test 3: Multi-turn Context Condensation", passed3, f"Length: {len(res3['answer'])} chars, Latency: {res3['elapsed']:.1f}s"))

    # --- TEST 4: AGENTIC MODE (LangGraph with autonomous tools) ---
    log_header("TEST 4: Agentic Mode (LangGraph Tool Loop)")
    q4 = "Under Section 319 of the Cr.P.C., can a trial court add new individuals as accused persons based merely on suspicion?"
    print(f"Query: {q4}\nMode: Agentic (agentic=True)")
    
    res4 = stream_chat(q4, token, agentic=True)
    print(f"\n--- Latency: {res4['elapsed']:.2f}s ---")
    print(f"--- Agent Reasoning & Step Thoughts ({len(res4['thoughts'])}): ---")
    for t in res4["thoughts"]:
        print(f"  • {t}")
    print(f"\n--- Answer Preview ({len(res4['answer'])} chars) ---")
    print(res4["answer"][:400] + ("..." if len(res4["answer"]) > 400 else ""))

    ans4_lower = res4["answer"].lower()
    has_suspicion_rule = any(w in ans4_lower for w in ["no", "mere suspicion", "sparingly", "strong evidence", "more than", "prima facie"])
    passed4 = has_suspicion_rule and len(res4["answer"]) > 50
    test_results.append(("Test 4: Agentic Mode (LangGraph / Tools)", passed4, f"Length: {len(res4['answer'])} chars, Latency: {res4['elapsed']:.1f}s"))

    # --- TEST 5: HISTORY RECORDING AUDIT ---
    log_header("TEST 5: Query History Audit")
    req_h = urllib.request.Request(f"{BASE_URL}/api/history", headers={"Authorization": f"Bearer {token}"})
    with urllib.request.urlopen(req_h) as r_h:
        hist_data = json.loads(r_h.read().decode("utf-8"))
    
    print(f"Total entries in history.json: {len(hist_data)}")
    print("Latest 3 recorded queries:")
    for h in hist_data[:3]:
        print(f"  • ID {h.get('id')} ({h.get('date')}): {h.get('query')[:50]}... [Model: {h.get('metrics', {}).get('routed_model', 'N/A')}]")
    
    passed5 = len(hist_data) >= 77
    test_results.append(("Test 5: History Auto-Persistence", passed5, f"Total log entries: {len(hist_data)}"))

    # --- FINAL SCORECARD ---
    log_header("FINAL QA SCORECARD & VERDICT")
    total_tests = len(test_results)
    passed_tests = sum(1 for _, p, _ in test_results if p)
    for name, status, details in test_results:
        mark = "✅ PASS" if status else "❌ FAIL"
        print(f" {mark} | {name:<45} | {details}")
    
    print("-" * 75)
    print(f"Overall Result: {passed_tests}/{total_tests} Tests Passed ({passed_tests/total_tests*100:.0f}%)")
    if passed_tests == total_tests:
        print("Verdict: SYSTEM MEETS ALL QA BENCHMARK REQUIREMENTS FOR DEMO & PRODUCTION.")
    else:
        print("Verdict: ATTENTION REQUIRED ON FAILED TEST CASES.")

if __name__ == "__main__":
    run_qa_suite()
