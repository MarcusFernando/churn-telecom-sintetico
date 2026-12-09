from pathlib import Path
import re

patterns = {
    'segredos': r'''(?i)(?:api[_-]?key|secret|password|token)\s*[:=]\s*["'][^"'\s]{8,}''',
    'cpf_formatado': r'(?<!\d)\d{3}\.\d{3}\.\d{3}-\d{2}(?!\d)',
    'email': r'(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b',
    'telefone_formatado': r'(?<!\d)(?:\+55\s*)?\(\d{2}\)\s*\d{4,5}-\d{4}(?!\d)',
    'caminho_interno': r'/home/eco(?:/|\b)',
    'referencia_empregador': r'(?i)brasilhosp',
}
excluded = {'scan.py', 'VARREDURA.md', 'CARTAO-B10.md', 'SHA256SUMS'}
counts = dict.fromkeys(patterns, 0)
for path in Path('.').rglob('*'):
    if path.is_file() and path.name not in excluded and '.venv' not in path.parts and '__pycache__' not in path.parts:
        text = path.read_text(errors='replace')
        for name, pattern in patterns.items():
            counts[name] += len(re.findall(pattern, text))
for name, count in counts.items():
    print(f'{name}: {count}')
