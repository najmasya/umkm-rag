"""Ekstraksi dan validasi sitasi [S1] pada jawaban generator."""
import re

CITATION = re.compile(r'\[S(\d+)\]')


def extract_labels(text):
    labels = []
    for match in CITATION.finditer(text or ''):
        label = f'[S{int(match.group(1))}]'
        if label not in labels:
            labels.append(label)
    return labels


def validate(text, sources):
    labels = extract_labels(text)
    available = {source['label'] for source in sources}
    valid = [label for label in labels if label in available]
    invalid = [label for label in labels if label not in available]
    precision = len(valid) / len(labels) if labels else 0.0
    return {
        'labels': labels,
        'valid': valid,
        'invalid': invalid,
        'precision': precision,
    }


def cited_chunk_ids(text, sources):
    labels = set(extract_labels(text))
    return [source['chunk_id'] for source in sources if source['label'] in labels]


def finalize_answer(text, sources, no_context):
    answer = (text or '').strip()
    result = validate(answer, sources)
    if not sources or not answer:
        return no_context, {**result, 'abstained': True, 'reason': 'no_context'}
    if answer.casefold() == no_context.casefold():
        return no_context, {**result, 'abstained': True, 'reason': 'model_abstained'}
    if not result['labels']:
        return no_context, {**result, 'abstained': True, 'reason': 'no_citation'}
    if result['invalid']:
        return no_context, {**result, 'abstained': True, 'reason': 'invalid_citation'}
    return answer, {**result, 'abstained': False, 'reason': None}
