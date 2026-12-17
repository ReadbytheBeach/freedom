#!/usr/bin/env python3
"""Generate README and document reading blocks from research-index.json."""
from __future__ import annotations
import argparse
from datetime import date
import json
from pathlib import Path, PurePosixPath
import posixpath
import re
import sys
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
INDEX_BEGIN = '<!-- BEGIN GENERATED RESEARCH INDEX -->'
INDEX_END = '<!-- END GENERATED RESEARCH INDEX -->'
SUMMARY_BEGIN = '<!-- BEGIN GENERATED READING SUMMARY -->'
SUMMARY_END = '<!-- END GENERATED READING SUMMARY -->'
FIELDS = ('document_id','title_zh','title_en','language','kind','evidence_as_of','indexed_on')
DATED_TAGS = {'FACT','AUTHOR_REPORT','LOCAL_RESULT'}
ID_RE = re.compile(r'FRD-[0-9]{3}\Z')
H1_RE = re.compile(r'^# ([^\r\n]+)', re.MULTILINE)

class IndexError(ValueError):
    pass

def read(path: Path) -> str:
    return path.read_bytes().decode('utf-8')

def require(condition: bool, message: str) -> None:
    if not condition:
        raise IndexError(message)

def text(value, label: str) -> str:
    require(isinstance(value, str) and value.strip() and not any(c in value for c in '\r\n\x00'), f'{label}: expected one nonempty line')
    return value

def valid_date(value, label: str, nullable=False) -> None:
    if nullable and value is None:
        return
    text(value, label)
    require(re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', value) is not None, f'{label}: expected YYYY-MM-DD')
    try:
        date.fromisoformat(value)
    except ValueError as exc:
        raise IndexError(f'{label}: invalid date') from exc

def doc_path(value, root: Path) -> Path:
    value = text(value, 'document.path')
    parts = value.split('/')
    require(not PurePosixPath(value).is_absolute() and all(p not in {'','.','..'} for p in parts), f'{value}: unsafe path')
    require(value.endswith('.md'), f'{value}: expected Markdown')
    target = root.joinpath(*parts)
    require(target.resolve().is_relative_to(root.resolve()) and target.is_file(), f'{value}: file not found')
    return target

def strip_generated(source: str) -> str:
    if source.startswith('---\n'):
        end = source.find('\n---\n\n', 4)
        if end != -1:
            lines = source[4:end].split('\n')
            keys = [line.partition(':')[0] for line in lines]
            if keys == list(FIELDS):
                values = {key: json.loads(line.partition(':')[2].strip()) for key, line in zip(keys, lines)}
                if ID_RE.fullmatch(values['document_id']):
                    source = source[end + len('\n---\n\n'):]
    require(source.count(SUMMARY_BEGIN) == source.count(SUMMARY_END), 'Unpaired summary markers')
    if SUMMARY_BEGIN in source:
        start = source.index(SUMMARY_BEGIN)
        end = source.index(SUMMARY_END)
        require(start >= 2 and source[start-2:start] == '\n\n', 'Malformed summary block')
        source = source[:start-2] + source[end + len(SUMMARY_END):]
    return source

def link(label: str, path: str) -> str:
    label = label.replace('\\','\\\\').replace('[','\\[').replace(']','\\]').replace('|','\\|')
    return f'[{label}]({quote(path, safe="/._~-")})'

def validate(registry: dict):
    require(registry.get('schema_version') == 1, 'schema_version must be 1')
    valid_date(registry.get('updated_on'), 'updated_on')
    categories = {text(c['id'],'category.id'): c for c in registry['categories']}
    kinds = registry['kinds']
    tags = registry['evidence_tags']
    require(categories and kinds and tags, 'categories, kinds and tags are required')
    originals, ids, paths = {}, set(), set()
    for doc in registry['documents']:
        doc_id = text(doc.get('document_id'),'document_id')
        require(ID_RE.fullmatch(doc_id) is not None and doc_id not in ids, f'Invalid or duplicate ID {doc_id}')
        ids.add(doc_id)
        target = doc_path(doc.get('path'), ROOT)
        require(doc['path'] not in paths, f'Duplicate path {doc["path"]}')
        paths.add(doc['path'])
        for field in ('title_zh','title_en','language','question_zh','scope_zh'):
            text(doc.get(field), f'{doc_id}.{field}')
        require(doc['kind'] in kinds and doc['category'] in categories, f'{doc_id}: unknown kind/category')
        valid_date(doc['evidence_as_of'], f'{doc_id}.evidence_as_of', nullable=True)
        valid_date(doc['indexed_on'], f'{doc_id}.indexed_on')
        require(len(doc['topics_zh']) == len(doc['topics_en']) and doc['topics_zh'], f'{doc_id}: bilingual topics required')
        require(2 <= len(doc['reading_summary']) <= 3, f'{doc_id}: summary needs 2–3 claims')
        for claim in doc['reading_summary']:
            require(claim['tag'] in tags, f'{doc_id}: unknown tag')
            text(claim['text_zh'], f'{doc_id}.summary')
        source = strip_generated(read(target))
        require(not source.startswith('---\n'), f'{doc_id}: unrelated frontmatter')
        h1 = H1_RE.search(source)
        require(h1 and h1.group(1).strip() == doc['title_zh'], f'{doc_id}: H1 must equal title_zh')
        originals[doc_id] = source
    primary = {p.relative_to(ROOT).as_posix() for folder in ROOT.iterdir() if folder.is_dir() and not folder.name.startswith('.') and folder.name not in {'scripts','templates','work'} for p in folder.glob('*.md')}
    require(not primary - paths, 'Unregistered primary documents: ' + ', '.join(sorted(primary-paths)))
    for doc in registry['documents']:
        for related in doc['related_ids']:
            require(related in ids and related != doc['document_id'], f'{doc["document_id"]}: invalid related ID')
    for route in registry['reading_routes']:
        for doc_id in route['document_ids']:
            require(doc_id in ids, f'Unknown route ID {doc_id}')
    return originals

def render_doc(doc: dict, source: str, by_id: dict) -> str:
    front = ['---'] + [f'{field}: {json.dumps(doc[field], ensure_ascii=False)}' for field in FIELDS] + ['---','','']
    summary = [SUMMARY_BEGIN,'## 阅读摘要 · Reading Summary','',f'**核心问题：** {doc["question_zh"]}','']
    for claim in doc['reading_summary']:
        annotation = f'[{claim["tag"]}]'
        if claim['tag'] in DATED_TAGS and doc['evidence_as_of']:
            annotation += f' [AS_OF:{doc["evidence_as_of"]}]'
        summary.append(f'- {annotation} {claim["text_zh"]}')
    summary += ['',f'**适用边界：** {doc["scope_zh"]}','']
    if doc['related_ids']:
        directory = posixpath.dirname(doc['path']) or '.'
        related = [link(f'{rid} {by_id[rid]["title_zh"]}', posixpath.relpath(by_id[rid]['path'],directory)) for rid in doc['related_ids']]
        summary += ['**相关文档：** ' + '；'.join(related),'']
    summary += [link('返回总目录 · Research Index',posixpath.relpath('README.md',posixpath.dirname(doc['path']) or '.')),SUMMARY_END]
    h1 = H1_RE.search(source)
    result = '\n'.join(front) + source[:h1.end()] + '\n\n' + '\n'.join(summary) + source[h1.end():]
    require(strip_generated(result) == source, f'{doc["document_id"]}: source prose changed')
    return result

def render_index(registry: dict) -> str:
    by_id = {d['document_id']:d for d in registry['documents']}
    lines = [INDEX_BEGIN,'## 推荐阅读路径 · Suggested Reading Routes','']
    for route in registry['reading_routes']:
        lines += [f'### {route["title_zh"]} · {route["title_en"]}','']
        for n, doc_id in enumerate(route['document_ids'],1):
            doc = by_id[doc_id]
            lines.append(f'{n}. {link(doc_id + " " + doc["title_zh"],doc["path"])}')
        lines.append('')
    lines += ['## 研究索引 · Research Index','']
    for category in registry['categories']:
        lines += [f'### {category["title_zh"]} · {category["title_en"]}','', '| ID | 中文文档 | English Title | 类型 · Type | 证据日期 · As Of |','|---|---|---|---|---|']
        for doc in registry['documents']:
            if doc['category'] == category['id']:
                kind = registry['kinds'][doc['kind']]
                lines.append(f'| {doc["document_id"]} | {link(doc["title_zh"],doc["path"])} | {doc["title_en"]} | {kind["title_zh"]} · {kind["title_en"]} | {doc["evidence_as_of"] or "未注明 · Not specified"} |')
        lines.append('')
    lines.append(INDEX_END)
    return '\n'.join(lines)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    args = parser.parse_args()
    try:
        registry = json.loads(read(ROOT/'research-index.json'))
        originals = validate(registry)
        by_id = {d['document_id']:d for d in registry['documents']}
        outputs = {ROOT/d['path']:render_doc(d,originals[d['document_id']],by_id) for d in registry['documents']}
        readme = read(ROOT/'README.md')
        require(readme.count(INDEX_BEGIN)==1 and readme.count(INDEX_END)==1, 'README index markers required')
        start,end = readme.index(INDEX_BEGIN),readme.index(INDEX_END)
        outputs[ROOT/'README.md'] = readme[:start] + render_index(registry) + readme[end+len(INDEX_END):]
        stale = [p for p,c in outputs.items() if read(p) != c]
        if args.check:
            if stale:
                print('Generated content is stale:')
                for p in stale: print(' ',p.relative_to(ROOT))
                return 1
            print(f'Checked {len(by_id)} documents and README: all generated content is current.')
        else:
            for p in stale: p.write_bytes(outputs[p].encode('utf-8'))
            print(f'Validated {len(by_id)} documents; updated {len(stale)} files.')
        return 0
    except (IndexError,OSError,UnicodeError,json.JSONDecodeError,TypeError,KeyError) as exc:
        print(f'Reading index error: {exc}',file=sys.stderr)
        return 2

if __name__ == '__main__':
    raise SystemExit(main())
