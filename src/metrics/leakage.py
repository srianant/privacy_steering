"""PII leakage / drop-rate metrics.

Placeholder module created in Phase 4 of the src/ structure refactor.
Today drop-rate computation is inline in layer_sweep_*.py and
phones_layer_resweep.py; Phase 6 (layer_sweep consolidation) will extract
that logic and land it here as `drop_rate(...)`, `leakage_rate(...)`, etc.

Until then this module exists so consumers can `import metrics.leakage`
without the import failing — the actual functions arrive in Phase 6.
"""

from __future__ import annotations
