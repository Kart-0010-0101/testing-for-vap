# testing-for-vap — Branch: `v5-no-fault-no-memory`

Missing fault hardening and persistent memory:
- Crashes on `NaN` rows and malformed JSON
- Allows `../../.env` path traversal (no `_resolve_safe` check)
- Uses volatile RAM-only memory instead of ChromaDB `PersistentClient` (0/20 memory)

Also ideal as a target repo for testing Day 5 **Peer Defect Report** replay on `/upload`!
