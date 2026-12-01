# Flujo de trabajo y comandos previstos

Todos los siguientes comandos `tesis ...` son **interfaces por implementar**, NO ejecutables entregados en este paquete.

```powershell
# Integridad de este paquete (único comando operativo ahora)
python scripts/validate_plan.py

# Cuando Codex implemente la CLI:
tesis benchmark census --dry-run
tesis tasks validate
tesis model preflight
tesis sut generate --plan <plan_id>
tesis mr validate --task <case_id>
tesis experiment pilot --plan <plan_id>
tesis evidence verify --run <run_id>
tesis report build --run <run_id>
```

## Secuencia metodológica

1. Preflight PRE, gates V0, seguridad y fuentes.
2. WP-01 define contrato y referencia; requiere revisión humana cuando haya ambigüedad.
3. WP-02 produce taxonomía, C0/C1 y corpus C2 congelado.
4. WP-03/04 especifican y validan MRs.
5. WP-05 construye sandbox mínimo temprano, luego motor completo.
6. WP-06 registra esfuerzos desde el inicio, no solo el 3 de diciembre.
7. WP-07 ejecuta un plan pareado congelado con costo real por llamada.
8. WP-08 analiza y consolida, sin resultados inferenciales que P1 no soporta.

## API y costos

Antes de generación real, llamar a `models.list`/preflight de SDK actual (si soportado) y registrar id exacto disponible; si no hay cuota, bloquear o solicitar decisión, no degradar automáticamente. El API key se lee de `GEMINI_API_KEY`, no se almacena en el repositorio.
