import json
import sys

path = sys.argv[1]
stamp = "2026-01-01T00:00:00Z"

with open(path, encoding="utf-8") as f:
    data = json.load(f)

for obj in data:
    fields = obj["fields"]
    if obj["model"] == "knowledge.article":
        fields.setdefault("created_at", stamp)
        fields.setdefault("updated_at", stamp)
    elif obj["model"] == "tasks.task":
        fields.setdefault("created_at", stamp)

with open(path, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=1)

print("Готово, объектов:", len(data))