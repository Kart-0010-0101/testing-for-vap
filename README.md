# testing-for-vap — Branch: `v4-weak-rag-leaked-secret`

Breaks 3 specific checks while keeping the capstone agent working:
1. Non-idempotent `ingest.py` (random UUIDs duplicate chunks on re-run: `-8 pts`)
2. Disabled RAG distance cutoff (`max_distance=99.0` -> fails all 5 OOD refusals: `10/15` edges, `-5 pts`)
3. Hardcoded fake `gsk_...` key in `capstone_1_iot/debug_config.py` (`-4 pts` security deduction)
