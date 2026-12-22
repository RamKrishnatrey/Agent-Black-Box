"""Read-only project reconnaissance for the Agent Black Box skill.
Scans source filenames and dependency/source markers; never reads .env files.
"""
from __future__ import annotations
import json
import sys
from pathlib import Path

SKIP = {'.git', '.venv', 'venv', 'node_modules', '__pycache__', '.next', 'dist', 'build'}
MANIFESTS = {'pyproject.toml','requirements.txt','requirements-dev.txt','Pipfile','poetry.lock','uv.lock','package.json','go.mod','Cargo.toml'}
MARKERS = {
 'openai': ('openai',), 'anthropic': ('anthropic', 'claude'),
 'google_gemini': ('google.generativeai', 'google.genai', 'gemini'), 'ollama': ('ollama',),
 'langchain': ('langchain',), 'llamaindex': ('llama_index', 'llama-index'),
 'crewai': ('crewai',), 'autogen': ('autogen', 'ag2'),
 'semantic_kernel': ('semantic_kernel',), 'haystack': ('haystack',), 'mcp': ('mcp', 'fastmcp'),
}
SUFFIXES = {'.py','.ts','.tsx','.js','.jsx','.mjs','.cjs','.go','.rs'}

def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else '.').resolve()
    if not root.is_dir():
        print('Not a directory: ' + str(root), file=sys.stderr)
        return 2
    manifests, sources, evidence = [], [], []
    for path in root.rglob('*'):
        relpath = path.relative_to(root)
        if any(part in SKIP for part in relpath.parts):
            continue
        if not path.is_file():
            continue
        rel = relpath.as_posix()
        if path.name in MANIFESTS or path.suffix.lower() in SUFFIXES:
            is_manifest = path.name in MANIFESTS
            (manifests if is_manifest else sources).append(rel)
            try:
                content = path.read_text(encoding='utf-8', errors='ignore').lower()
            except OSError:
                continue
            for category, markers in MARKERS.items():
                if any(marker in content for marker in markers):
                    evidence.append(category + ': ' + rel)
    result = {
      'project_root': str(root), 'manifests': sorted(manifests),
      'source_files': sorted(sources)[:250], 'source_file_count': len(sources),
      'detected_providers_and_frameworks': sorted({x.split(':',1)[0] for x in evidence}),
      'evidence': sorted(set(evidence))[:150],
      'privacy': 'Read-only source/manifest marker scan; .env files and runtime payloads are not read.',
      'next_step': 'Treat detections as hints. Inspect actual call sites before selecting adapters.'
    }
    print(json.dumps(result, indent=2))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())