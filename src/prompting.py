"""Pemuatan prompt versioned dan penyusunan konteks generator."""
import hashlib
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROMPT_DIR = ROOT / 'prompts'


@lru_cache(maxsize=8)
def load_system_prompt(prompt_id='generator', version='v1'):
    path = PROMPT_DIR / f'{prompt_id}_{version}.md'
    if not path.is_file():
        raise ValueError(f'Prompt tidak ditemukan: {path.relative_to(ROOT)}')
    text = path.read_text(encoding='utf-8').strip()
    if not text:
        raise ValueError(f'Prompt kosong: {path.relative_to(ROOT)}')
    return {
        'id': prompt_id,
        'version': version,
        'path': str(path.relative_to(ROOT)),
        'sha256': hashlib.sha256(text.encode('utf-8')).hexdigest(),
        'text': text,
    }


def render_system_prompt(prompt, no_context):
    return prompt['text'].replace('{no_context}', no_context)


def context_block(label, source, content):
    metadata = '\n'.join(f'{key}: {value}' for key, value in source.items() if value is not None)
    return f'{label}\n{metadata}\n\n{content}'


def build_messages(system, question, contexts):
    return [
        {'role': 'system', 'content': system},
        {'role': 'user', 'content': 'KONTEKS:\n' + '\n\n'.join(contexts) + '\n\nPERTANYAAN:\n' + question},
    ]
