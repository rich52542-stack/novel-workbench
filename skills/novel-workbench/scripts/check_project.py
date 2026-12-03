#!/usr/bin/env python3
"""Read-only structural checks for novel-workbench projects (Python 3.9+)."""

import argparse
import hashlib
import json
import re
from pathlib import Path

REQUIRED_FILES = (
    '00-写作规则.md', '01-项目状态.md', '02-设定.md', '03-人物.md',
    '04-大纲.md', '05-开书记录.md', '06-创作约定.md',
    '记录-人物现状.md', '记录-伏笔.md', '记录-时间线.md', '记录-废弃设定.md',
)


def check_project(project):
    root = Path(project).expanduser().resolve()
    result = {'errors': [], 'warnings': [], 'candidate_sha256': None}

    def error(message):
        result['errors'].append(message)

    def warning(message):
        result['warnings'].append(message)

    def local_file(value, label):
        relative = Path(value)
        if relative.is_absolute():
            error(f'{label}应填写项目内相对路径。')
            return None
        resolved = (root / relative).resolve()
        try:
            resolved.relative_to(root)
        except ValueError:
            error(f'{label}指向项目目录外。')
            return None
        if not resolved.is_file():
            error(f'{label}文件不存在：{value}')
            return None
        return resolved

    def read_utf8(path, label):
        try:
            return path.read_text(encoding='utf-8')
        except (OSError, UnicodeError):
            error(f'{label}无法作为 UTF-8 文本读取。')
            return None

    if not root.is_dir():
        error('小说项目目录不存在。')
        return result

    files = {}
    for name in REQUIRED_FILES:
        files[name] = local_file(name, name)
    for name in ('正文', '待确认'):
        directory = (root / name).resolve()
        try:
            directory.relative_to(root)
        except ValueError:
            error(f'{name}目录指向项目外。')
            continue
        if not directory.is_dir():
            error(f'缺少目录：{name}/')

    state_path = files['01-项目状态.md']
    if state_path is None:
        return result
    state = read_utf8(state_path, '项目状态')
    if state is None:
        return result

    def field(name):
        values = re.findall(r'^- ' + re.escape(name) + r'：[ \t]*(.*?)[ \t]*$', state, re.M)
        if len(values) != 1 or not values[0]:
            error(f'项目状态中“{name}”须有且只有一个非空字段。')
            return None
        return values[0].strip().strip('`')

    revision = field('记录版本')
    if revision is not None and not re.fullmatch(r'[0-9]+', revision):
        error('记录版本须为非负整数。')
    stage = field('当前阶段')
    if stage is not None and stage.split('（', 1)[0] not in ('开书', '写正文', '卷末', '完本'):
        error('当前阶段不属于开书、写正文、卷末、完本。')

    candidate = field('当前唯一候选')
    expected_hash = field('候选 SHA-256')
    if candidate not in (None, '无'):
        candidate_path = local_file(candidate, '当前唯一候选')
        if candidate_path is not None:
            try:
                actual_hash = hashlib.sha256(candidate_path.read_bytes()).hexdigest()
                result['candidate_sha256'] = actual_hash
                if expected_hash == '无':
                    warning('候选摘要尚未登记；请核对输出摘要并登记后再采用。')
                elif expected_hash is not None:
                    if not re.fullmatch(r'[0-9a-fA-F]{64}', expected_hash):
                        error('候选 SHA-256 格式无效。')
                    elif actual_hash != expected_hash.lower():
                        error('候选内容与已登记 SHA-256 不一致；先核对版本。')
            except OSError:
                error('候选文件无法读取。')
    elif candidate == '无' and expected_hash not in (None, '无'):
        error('没有当前候选时，候选 SHA-256 应为“无”。')

    operation = field('当前操作')
    if operation not in (None, '无'):
        operation_path = local_file(operation, '当前操作')
        if operation_path is not None:
            op_text = read_utf8(operation_path, '当前操作')
            if op_text is not None:
                op_status = re.findall(r'^- 状态：\s*(.*?)\s*$', op_text, re.M)
                if op_status in (['完成'], ['已完成']):
                    warning('当前操作已标完成，请核对状态和记录版本是否完成收尾。')
                else:
                    warning('存在当前操作；先核对并恢复，再推进依赖它的正文。')

    pending = field('待复查章节')
    if pending not in (None, '无'):
        warning(f'存在待复查范围：{pending}。')
    if re.search(r'^- 状态：进行中\s*$', state, re.M):
        warning('最近一次回写仍为进行中。')
        if operation == '无':
            warning('回写进行中但没有当前操作路径，需依据旧清单盘点并补记。')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project', type=Path)
    args = parser.parse_args()
    result = check_project(args.project)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if result['errors'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
