# Contrato funcional — `case_009`

- **Identificador PrepBench:** `case_009`
- **Versión y commit fuente:** PrepBench `v0.1.0` (`993a3139da932e144d588f7b775d092827fc89c8`), modo `clarified`
- **Hash de `query_full.md`:** `981e06c319c66518e5e80c47ff2fb7285879e87693d8aa960f7d064cbe2d42c5`
- **Estado de revisión humana:** `APROBADO` (`mrcastilla8`, `2026-12-08`, dentro de su dominio y límites documentados)

## Entradas y esquemas

- `input_01.csv` (`sha256: bf98319f9007a8f34c7c415460e8feffa5d5fe83b132134cac9338bf554a9e6f`, `878` bytes): `Tweet` (texto).
- `input_02.csv` (`sha256: 7b0268f00c83a53078446df75b4a0ebf58ecf2cc1f007e2dabf29d6262fc078b`, `2389` bytes): `Rank`, `Word` (stop-words).

## Semántica de transformación

1. Remover la cadena literal `@C&BSudsCo` de cada `Tweet` (conservando puntuación y mayúsculas/minúsculas en el campo `Tweet` final).
2. Crear una copia limpia del `Tweet` sin handle conservando solo caracteres alfabéticos (`A-Z`, `a-z`) y espacios; dividir por espacios en tokens.
3. Expandir al grano `(Tweet, Words)` conservando solo la **primera ocurrencia** de cada token dentro de cada tweet (en orden de aparición).
4. Normalizar tanto los tokens como las stop-words de `input_02.csv` eliminando caracteres no alfabéticos y convirtiendo a minúsculas; excluir los tokens cuya forma normalizada esté en el conjunto de stop-words normalizadas.
5. Emitir `Words` (token antes de normalizar a minúsculas) y `Tweet` (texto original sin `@C&BSudsCo`).

## Política de columnas, tipos, nulos, duplicados y orden

- **Columnas exactas (2):** `Words`, `Tweet`.
- **Duplicados:** Deduplicación por `(Tweet, Words)` en grano exacto; una misma palabra repetida en distintos tweets sí genera múltiples filas.
- **Orden:** No se especifica orden global obligatorio entre tweets, pero dentro de cada tweet se preserva orden de primera aparición; comparación independiente del orden de filas por defecto.

## Casos frontera y ambigüedades detectadas

- **Ambigüedad:** Si al remover `@C&BSudsCo` quedan espacios dobles o iniciales/finales en `Tweet`, ¿se hace `.strip()` o se deja literal? El texto dice *"removing `@C&BSudsCo` only"*, lo cual sugiere reemplazo literal sin `strip` adicional; se verificará en contraste de `WP-01-T04`.
- **Frontera:** Deduplicación sensible a mayúsculas/minúsculas antes o después de tokenizar (p.ej., `"Soap"` vs `"soap"` en el mismo tweet).

## Evidencia de interpretación

Derivado exclusivamente de `data/case_009/query_full.md` y encabezados de `inputs/*.csv`.
