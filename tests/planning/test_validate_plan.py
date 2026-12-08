"""Pruebas negativas del validador, ejecutables sin dependencias externas."""
import json
import tempfile
import unittest
from pathlib import Path
from scripts.validate_plan import ROOT, check_plan

class TestPlanValidator(unittest.TestCase):
    def test_plan_original(self):
        self.assertEqual(check_plan(ROOT, check_hashes=False), [])

    def make_temp_plan(self):
        tmp = tempfile.TemporaryDirectory()
        from shutil import copytree
        root = Path(tmp.name)/'plan'
        copytree(ROOT, root)
        self.addCleanup(tmp.cleanup)
        return root

    def change_task(self, root, tid, field, value):
        p = root/'planning/tasks.json'
        data=json.loads(p.read_text(encoding='utf-8'))
        for t in data['tasks']:
            if t['id']==tid:
                t[field]=value
                break
        p.write_text(json.dumps(data,ensure_ascii=False,indent=2), encoding='utf-8')

    def test_missing_card(self):
        r = self.make_temp_plan()
        (r/'docs/tasks/PRE-01.md').unlink()
        self.assertTrue(any('falta ficha' in e for e in check_plan(r, check_hashes=False)))

    def test_removed_critical_dependency(self):
        r = self.make_temp_plan()
        self.change_task(r, 'WP-07-T02','dependencies',['WP-07-T01'])
        self.assertTrue(any('falta dependencia metodológica' in e for e in check_plan(r,check_hashes=False)))

    def test_circular_dependency(self):
        r = self.make_temp_plan()
        self.change_task(r, 'PRE-03','dependencies',['WP-08-T09'])
        self.assertTrue(any('Ciclo de dependencias' in e for e in check_plan(r,check_hashes=False)))

    def test_false_completion_without_human_review(self):
        r = self.make_temp_plan()
        self.change_task(r, 'WP-04-T09','status','COMPLETADO')
        self.assertTrue(any('sin aprobación humana' in e for e in check_plan(r,check_hashes=False)))

    def test_restricted_review_requires_documented_restrictions(self):
        r = self.make_temp_plan()
        self.change_task(r, 'WP-04-T09', 'technical_review', 'APROBADA')
        self.change_task(r, 'WP-04-T09', 'methodological_review', 'RESTRINGIDA')
        self.change_task(r, 'WP-04-T09', 'status', 'COMPLETADO')
        self.assertTrue(any('RESTRINGIDA sin methodological_restrictions' in e for e in check_plan(r, check_hashes=False)))

        self.change_task(r, 'WP-04-T09', 'methodological_restrictions', ['Uso restringido al dominio validado'])
        self.assertEqual(check_plan(r, check_hashes=False), [])

    def test_rejected_review_cannot_complete(self):
        r = self.make_temp_plan()
        self.change_task(r, 'WP-04-T09', 'technical_review', 'APROBADA')
        self.change_task(r, 'WP-04-T09', 'methodological_review', 'RECHAZADA')
        self.change_task(r, 'WP-04-T09', 'status', 'COMPLETADO')
        self.assertTrue(any('sin aprobación humana' in e for e in check_plan(r, check_hashes=False)))

    def test_broken_local_link(self):
        r = self.make_temp_plan()
        with (r/'README.md').open('a',encoding='utf-8') as f:
            f.write('\n[referencia imposible](docs/archivo_inexistente.md)\n')
        self.assertTrue(any('Link local roto' in e for e in check_plan(r,check_hashes=False)))

    def test_hash_mutation(self):
        r = self.make_temp_plan()
        (r/'README.md').write_text('Contenido alterado',encoding='utf-8')
        self.assertTrue(any('Hash alterado' in e for e in check_plan(r,check_hashes=True)))

if __name__ == '__main__':
    unittest.main()
