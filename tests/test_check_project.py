"""Behavior checks for the read-only project checker; creates temporary fixtures."""

import hashlib
import importlib.util
import shutil
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / 'skills' / 'novel-workbench'
SPEC = importlib.util.spec_from_file_location('check_project', SKILL / 'scripts' / 'check_project.py')
CHECKER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECKER)


class ProjectCheckTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / 'book'
        self.root.mkdir()
        for template in (SKILL / 'assets' / '档案模板').glob('*.md'):
            if template.name not in ('操作记录模板.md', '记录-资源.md'):
                shutil.copyfile(template, self.root / template.name)
        shutil.copyfile(SKILL / 'assets' / '写作规则-默认版.md', self.root / '00-写作规则.md')
        (self.root / '正文').mkdir()
        (self.root / '待确认').mkdir()

    def set_field(self, name, value):
        state = self.root / '01-项目状态.md'
        lines = state.read_text().splitlines()
        prefix = '- ' + name + '：'
        lines = [prefix + value if line.startswith(prefix) else line for line in lines]
        state.write_text('\n'.join(lines) + '\n')

    def snapshot(self):
        return {str(p.relative_to(self.root)): p.read_bytes()
                for p in self.root.rglob('*') if p.is_file()}

    def candidate(self):
        path = self.root / '待确认' / '第001章-v2-候选.md'
        path.write_text('正文测试：她把信收进柜子。\n')
        self.set_field('当前唯一候选', str(path.relative_to(self.root)))
        self.set_field('候选 SHA-256', hashlib.sha256(path.read_bytes()).hexdigest())
        return path

    def test_new_template_and_check_are_read_only(self):
        before = self.snapshot()
        self.assertEqual(CHECKER.check_project(self.root)['errors'], [])
        self.assertEqual(before, self.snapshot())

    def test_registered_candidate_and_read_only_hash(self):
        path = self.candidate()
        before = self.snapshot()
        result = CHECKER.check_project(self.root)
        self.assertEqual(result['errors'], [])
        self.assertEqual(result['candidate_sha256'], hashlib.sha256(path.read_bytes()).hexdigest())
        self.assertEqual(before, self.snapshot())

    def test_edit_after_registration_is_detected(self):
        path = self.candidate()
        path.write_text('另一版正文\n')
        self.assertTrue(any('不一致' in e for e in CHECKER.check_project(self.root)['errors']))

    def test_missing_candidate_is_detected(self):
        self.set_field('当前唯一候选', '待确认/不存在.md')
        self.assertTrue(any('不存在' in e for e in CHECKER.check_project(self.root)['errors']))

    def test_unregistered_hash_is_a_warning(self):
        self.candidate()
        self.set_field('候选 SHA-256', '无')
        result = CHECKER.check_project(self.root)
        self.assertEqual(result['errors'], [])
        self.assertTrue(any('尚未登记' in w for w in result['warnings']))

    def test_traversal_is_rejected_before_read(self):
        (self.root.parent / 'outside.md').write_text('outside')
        self.set_field('当前唯一候选', '../outside.md')
        result = CHECKER.check_project(self.root)
        self.assertTrue(any('目录外' in e for e in result['errors']))
        self.assertIsNone(result['candidate_sha256'])

    def test_symlink_outside_is_rejected(self):
        outside = self.root.parent / 'outside.md'
        outside.write_text('outside')
        (self.root / '待确认' / 'link.md').symlink_to(outside)
        self.set_field('当前唯一候选', '待确认/link.md')
        self.assertTrue(CHECKER.check_project(self.root)['errors'])

    def test_pending_recovery_and_revision_are_reported(self):
        directory = self.root / '记录-操作'
        directory.mkdir()
        (directory / 'OP-001.md').write_text('# 操作\n- 状态：进行中\n')
        self.set_field('当前操作', '记录-操作/OP-001.md')
        self.set_field('待复查章节', '第005至012章')
        result = CHECKER.check_project(self.root)
        self.assertEqual(result['errors'], [])
        self.assertGreaterEqual(len(result['warnings']), 2)

    def test_duplicate_field_is_not_silently_selected(self):
        state = self.root / '01-项目状态.md'
        state.write_text(state.read_text() + '\n- 记录版本：2\n')
        self.assertTrue(any('只有一个' in e for e in CHECKER.check_project(self.root)['errors']))

    def test_invalid_revision_is_detected(self):
        self.set_field('记录版本', '-1')
        self.assertTrue(any('非负整数' in e for e in CHECKER.check_project(self.root)['errors']))

    def test_empty_field_does_not_consume_next_line(self):
        self.set_field('当前唯一候选', '')
        result = CHECKER.check_project(self.root)
        self.assertTrue(any('当前唯一候选' in e and '非空' in e for e in result['errors']))


if __name__ == '__main__':
    unittest.main()
