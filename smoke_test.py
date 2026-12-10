from modules.storage import Store
from modules.ai import RUBRIC
assert sum(RUBRIC.values()) == 100
store = Store()
store.add("smoke_test", {"ok": True})
assert store.list("smoke_test")[0]["payload"]["ok"] is True
print("EssayForge smoke test passed.")
