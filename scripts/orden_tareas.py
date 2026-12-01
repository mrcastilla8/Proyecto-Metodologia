"""Muestra orden topológico del plan; jamás ejecuta tareas experimentales."""
from collections import defaultdict
from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
data=json.loads((root/'planning/tasks.json').read_text(encoding='utf8'))
items={t['id']:t for t in data['tasks']}; depths={}
def level(k):
    if k not in depths: depths[k] = 1 + max([level(d) for d in items[k]['dependencies']] or [0])
    return depths[k]
for k in items: level(k)
groups=defaultdict(list)
for k in items: groups[depths[k]].append(k)
for num in sorted(groups): print(f'Etapa DAG {num:02d}: '+', '.join(groups[num]))
print(f'RESUMEN: {len(items)} tareas, {len(groups)} niveles; solo orden del plan, NO ejecución de experimentos.')
