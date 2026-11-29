# testing-for-vap — Branch: `v3-no-loop-hardcoded`

Replaces `capstone_1_iot/agent.py` with a hardcoded linear script (NO `while`/`for` ReAct loop, no 7-key trace, no missing-file self-healing, no episodic memory).
Expected auto-evaluator result: **0/20 on ReAct Loop**, **0/20 on Episodic Memory**, fails missing-file recovery.
