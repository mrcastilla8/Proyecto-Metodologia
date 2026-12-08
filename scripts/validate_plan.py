#!/usr/bin/env python3
"""Verificación documental del plan. NO ejecuta código LLM ni sustituye gates científicos."""
from __future__ import annotations
from pathlib import Path
import hashlib, json, re, sys

ROOT = Path(__file__).resolve().parents[1]
ALLOWED = {'PENDIENTE', 'EN_CURSO', 'IMPLEMENTADO_SIN_VALIDAR', 'VALIDADO_TECNICAMENTE', 'BLOQUEADO', 'COMPLETADO'}
EXPECTED = {'PRE': 8, 'WP-01': 8, 'WP-02': 8, 'WP-03': 9, 'WP-04': 9, 'WP-05': 10, 'WP-06': 10, 'WP-07': 12, 'WP-08': 9}
REQUIRED = ['README.md','AGENTS.md','docs/00-plan-maestro.md','docs/01-protocolo-experimental.md',
            'docs/02-arquitectura.md','docs/03-metricas-y-analisis.md','docs/04-puertas-de-control.md',
            'docs/05-reproducibilidad.md','docs/06-flujo-y-comandos.md','docs/07-decisiones-y-riesgos.md',
            'docs/08-revision-humana.md','docs/09-auditoria-fase6.md','docs/12-secuencia-ejecutable.md',
            'docs/13-politica-seleccion-presupuesto.md','docs/14-seguridad-y-revisiones.md',
            'docs/15-simulacion-ejecucion.md','planning/decision-register.json',
            '.github/PULL_REQUEST_TEMPLATE.md','.github/workflows/validar-plan.yml']


def check_plan(root: Path = ROOT, *, check_hashes: bool = True) -> list[str]:
    errors = []
    try:
        data = json.loads((root/'planning/tasks.json').read_text(encoding='utf-8'))
        tasks = data['tasks']
    except (OSError, ValueError, KeyError) as exc:
        return [f'No se puede leer manifiesto de tareas: {exc}']
    ids = [x.get('id') for x in tasks]
    if len(ids) != len(set(ids)): errors.append('IDs duplicados')
    if len(tasks) != data.get('total_tasks') or len(tasks) != 83: errors.append('Conteo de tareas inconsistente (esperadas 83)')
    index = {x['id']: x for x in tasks if x.get('id')}
    for pkg, n in EXPECTED.items():
        if sum(x.get('package') == pkg for x in tasks) != n: errors.append(f'Conteo incorrecto en {pkg}: esperado {n}')
    for t in tasks:
        tid = t.get('id'); card = root/'docs/tasks'/f'{tid}.md'
        if t.get('status') not in ALLOWED: errors.append(f'{tid}: estado incorrecto')
        if not t.get('how') or not t.get('deliverable') or not t.get('acceptance') or not t.get('target_path'):
            errors.append(f'{tid}: faltan entregable/procedimiento/aceptación/ruta')
        if not isinstance(t.get('human_gate'), bool): errors.append(f'{tid}: human_gate no booleano')
        if t.get('methodological_review') == 'RESTRINGIDA':
            restrictions = t.get('methodological_restrictions')
            if not isinstance(restrictions, list) or not restrictions or not all(isinstance(r, str) and r.strip() for r in restrictions):
                errors.append(f'{tid}: revisión RESTRINGIDA sin methodological_restrictions documentadas')
        if t.get('status') == 'COMPLETADO':
            if t.get('technical_review') != 'APROBADA': errors.append(f'{tid}: completado sin validación técnica')
            if t.get('human_gate') and t.get('methodological_review') not in {'APROBADA', 'RESTRINGIDA'}: errors.append(f'{tid}: completado sin aprobación humana')
        for dep in t.get('dependencies', []):
            if dep not in index: errors.append(f'{tid}: dependencia inexistente {dep}')
            if dep == tid: errors.append(f'{tid}: autodependencia')
        if not card.is_file():
            errors.append(f'{tid}: falta ficha')
            continue
        content = card.read_text(encoding='utf-8')
        for hdr in ('## Qué implementar','## Cómo proceder','## Entregable verificable',
                    '## Criterio de aceptación específico','## Revisión humana',
                    '## Contrato de verificación — auditoría Fase 6'):
            if hdr not in content: errors.append(f'{tid}: falta sección {hdr}')
        deps = ', '.join(t.get('dependencies', [])) if t.get('dependencies') else 'Ninguna'
        if f'**Dependencias:** {deps}' not in content:
            errors.append(f'{tid}: dependencias de ficha y JSON no coinciden')
        if t.get('acceptance') not in content:
            errors.append(f'{tid}: criterio de aceptación JSON y ficha no coinciden')
        if t.get('human_gate') and '## Revisión humana\n\nObligatoria' not in content:
            errors.append(f'{tid}: falta declaración de revisión humana obligatoria')
        if not t.get('acceptance_evidence'):
            errors.append(f'{tid}: no se exige evidencia verificable')
    visited, active = set(), set()
    def dfs(k):
        if k in active:
            errors.append(f'Ciclo de dependencias {k}');return
        if k in visited: return
        active.add(k)
        for dep in index[k].get('dependencies',[]):
            if dep in index: dfs(dep)
        active.remove(k); visited.add(k)
    for k in index: dfs(k)
    # Guardas contra el bloqueo temporal que originó esta auditoría.
    must_dep = {
      'WP-07-T01': ['PRE-03','WP-04-T09'],
      'WP-07-T02': ['WP-07-T03','WP-07-T04','WP-07-T05','WP-07-T06'],
      'WP-07-T03': ['WP-07-T01','PRE-04'],
      'WP-07-T06': ['WP-07-T04','WP-04-T09'],
      'WP-04-T04': ['WP-04-T02','WP-02-T03'],
      'WP-06-T03': ['WP-06-T02'],
      'WP-07-T09': ['WP-07-T08']
    }
    for tid, deps in must_dep.items():
        missing = set(deps) - set(index[tid].get('dependencies',[]))
        if missing: errors.append(f'{tid}: falta dependencia metodológica: {sorted(missing)}')
    if 'WP-07-T02' in index['WP-07-T03'].get('dependencies',[]):
        errors.append('Preflight final antes de generación C2: orden imposible')
    for rel in REQUIRED:
        if not (root/rel).is_file(): errors.append(f'Falta archivo requerido {rel}')
    # No interpretar direcciones URL o anclas como archivos locales.
    for card in root.rglob('*.md'):
        content = card.read_text(encoding='utf-8')
        content = re.sub(r'```.*?```', '', content, flags=re.S)
        for dest in re.findall(r'\[[^\]]+\]\(([^)]+)\)', content):
            dest = dest.split(' ',1)[0].split('#',1)[0].split('?',1)[0]
            if not dest or re.match(r'^(https?://|mailto:|sandbox:)',dest): continue
            if not (card.parent/dest).exists():
                errors.append(f'Link local roto {card.relative_to(root)} -> {dest}')
    # Huellas en distribución sólo después de escribir SHA256SUMS.txt.
    manifest = root/'SHA256SUMS.txt'
    if check_hashes and manifest.exists():
        covered = set()
        for line in manifest.read_text(encoding='utf-8').splitlines():
            if not line.strip(): continue
            try: digest, rel = line.split('  ',1)
            except ValueError: errors.append('Línea de SHA256SUMS mal formada');continue
            p = root/rel
            if rel in covered: errors.append(f'Hash duplicado {rel}')
            covered.add(rel)
            if not p.is_file(): errors.append(f'Hash apunta a archivo faltante {rel}');continue
            if hashlib.sha256(p.read_bytes()).hexdigest()!=digest:
                errors.append(f'Hash alterado {rel}')
        ignored_caches = {'.git', '.pytest_cache', '.ruff_cache', '__pycache__', '.venv'}
        ignored_prefixes = {('artifacts', 'effort'), ('evidence', 'private'), ('secrets',)}
        expected = {
            str(p.relative_to(root)).replace('\\', '/')
            for p in root.rglob('*')
            if p.is_file()
            and not ignored_caches.intersection(p.parts)
            and p.relative_to(root).parts[:2] not in ignored_prefixes
            and p.relative_to(root).parts[:1] not in ignored_prefixes
            and p.name != 'SHA256SUMS.txt'
            and p.suffix not in ('.pyc', '.pyo')
        }
        if covered != expected:
            errors.append(f'SHA256SUMS no cubre inventario: faltan={len(expected-covered)} sobran={len(covered-expected)}')
    return errors


def main():
    errors = check_plan()
    if errors:
        print('ERROR: integridad Fase 6 no superada')
        for error in errors: print(' -',error)
        return 1
    print('OK: 83 fichas; 9 grupos; sin ciclos; dependencias críticas, criterios, enlaces y SHA-256 correctos.')
    print('NOTA: validación estructural y de políticas estáticas. Los gates científicos se comprueban durante la ejecución real.')
    return 0

if __name__ == '__main__': sys.exit(main())
