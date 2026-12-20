"""Kontrak output Use Case C (Temporal Fact-Checking), ProjectPlan v0.2 Bagian 7.

Kontrak identik untuk B0-B6. Evidence hanya boleh menunjuk passage yang ada pada konteks retrieval.
"""
import json
import re

VERDICTS = ('SUPPORTED', 'REFUTED', 'NOT_ENOUGH_EVIDENCE')
FORBIDDEN_LABELS = ('compliant', 'approved')


def parse_json(text):
    """Ambil objek JSON pertama dari keluaran model; kembalikan None jika gagal."""
    if not text:
        return None
    text = re.sub(r'<think>.*?</think>', '', text, flags=re.S).strip()
    try:
        value = json.loads(text)
        return value if isinstance(value, dict) else None
    except json.JSONDecodeError:
        pass
    start = text.find('{')
    while start != -1:
        depth = 0
        for index in range(start, len(text)):
            char = text[index]
            depth += char == '{'
            depth -= char == '}'
            if depth == 0:
                try:
                    value = json.loads(text[start:index + 1])
                    if isinstance(value, dict):
                        return value
                except json.JSONDecodeError:
                    pass
                break
        start = text.find('{', start + 1)
    return None


def normalize_verdict(value):
    text = str(value or '').strip().upper().replace(' ', '_').replace('-', '_')
    if text in VERDICTS:
        return text
    if text in ('NEI', 'NOT_ENOUGH', 'UNKNOWN', 'ABSTAIN'):
        return 'NOT_ENOUGH_EVIDENCE'
    return None


def aggregate(verdicts):
    """Aturan agregasi (ADR): ada REFUTED -> REFUTED; semua SUPPORTED -> SUPPORTED; selain itu NEE."""
    if not verdicts:
        return 'NOT_ENOUGH_EVIDENCE'
    if 'REFUTED' in verdicts:
        return 'REFUTED'
    if all(item == 'SUPPORTED' for item in verdicts):
        return 'SUPPORTED'
    return 'NOT_ENOUGH_EVIDENCE'


def _label(value):
    match = re.search(r'S\s*(\d+)', str(value), re.I)
    return f'S{int(match.group(1))}' if match else None


def _evidence(labels, sources, flags):
    items = []
    for raw in labels if isinstance(labels, list) else [labels]:
        label = _label(raw.get('label') if isinstance(raw, dict) else raw)
        source = sources.get(label)
        if source is None:
            if raw:
                flags.add('citation_outside_context')
            continue
        item = {'doc_id': source['doc_id'], 'passage_id': source['chunk_id'], 'label': label,
                'version': source.get('publication_year'), 'valid_time': source.get('effective_date')}
        if item not in items:
            items.append(item)
    return items


def empty_contract(claim, as_of, reason, flags=None):
    return {'claim': claim, 'as_of': as_of, 'atomic_claims': [], 'final_verdict': 'NOT_ENOUGH_EVIDENCE',
            'abstain_reason': reason, 'clarification_needed': None, 'verification_flags': sorted(set(flags or []))}


def build_contract(raw, claim, as_of, sources, has_context):
    """Bentuk kontrak dari JSON model. `sources` memetakan label (S1..) ke info passage."""
    flags = set()
    if not isinstance(raw, dict):
        return empty_contract(claim, as_of, 'Keluaran model tidak dapat diparse sebagai kontrak JSON.',
                              ['contract_parse_failed'])
    atomic = []
    for index, item in enumerate(raw.get('atomic_claims') or [], 1):
        if not isinstance(item, dict):
            continue
        verdict = normalize_verdict(item.get('verdict')) or 'NOT_ENOUGH_EVIDENCE'
        evidence_for = _evidence(item.get('evidence_for') or [], sources, flags)
        evidence_against = _evidence(item.get('evidence_against') or [], sources, flags)
        if has_context and verdict != 'NOT_ENOUGH_EVIDENCE' and not (evidence_for or evidence_against):
            verdict = 'NOT_ENOUGH_EVIDENCE'          # verdict tanpa sitasi valid tidak boleh yakin
            flags.add('verdict_without_valid_citation')
        if not has_context and verdict != 'NOT_ENOUGH_EVIDENCE':
            flags.add('ungrounded_verdict')           # B0/B1: tidak ada retrieval, jadi tidak grounded
        rationale = str(item.get('rationale') or '').strip()
        if any(word in rationale.lower() for word in FORBIDDEN_LABELS):
            flags.add('forbidden_label_in_rationale')
        atomic.append({'id': str(item.get('id') or f'c{index}'), 'text': str(item.get('text') or claim).strip(),
                       'verdict': verdict, 'evidence_for': evidence_for, 'evidence_against': evidence_against,
                       'rationale': rationale})
        if evidence_for and evidence_against:
            flags.add('conflict_between_sources')
    if not atomic:
        verdict = normalize_verdict(raw.get('final_verdict')) or 'NOT_ENOUGH_EVIDENCE'
        atomic.append({'id': 'c1', 'text': claim, 'verdict': verdict, 'evidence_for': [], 'evidence_against': [],
                       'rationale': str(raw.get('rationale') or '').strip()})
        if verdict != 'NOT_ENOUGH_EVIDENCE':
            flags.add('verdict_without_valid_citation' if has_context else 'ungrounded_verdict')
            if has_context:
                atomic[0]['verdict'] = 'NOT_ENOUGH_EVIDENCE'
    final = aggregate([item['verdict'] for item in atomic])        # selalu diturunkan dari klaim atomik
    abstain = raw.get('abstain_reason')
    if final == 'NOT_ENOUGH_EVIDENCE' and not abstain:
        abstain = 'Bukti pada konteks tidak cukup untuk memutuskan.'
    for flag in raw.get('verification_flags') or []:
        if isinstance(flag, str) and re.fullmatch(r'[a-z_]{3,60}', flag):
            flags.add(flag)
    clarification = raw.get('clarification_needed')
    return {'claim': claim, 'as_of': as_of, 'atomic_claims': atomic, 'final_verdict': final,
            'abstain_reason': abstain if final == 'NOT_ENOUGH_EVIDENCE' else None,
            'clarification_needed': clarification if isinstance(clarification, (str, list)) and clarification else None,
            'verification_flags': sorted(flags)}


def recompute(contract):
    contract['final_verdict'] = aggregate([item['verdict'] for item in contract['atomic_claims']])
    if contract['final_verdict'] != 'NOT_ENOUGH_EVIDENCE':
        contract['abstain_reason'] = None
    elif not contract.get('abstain_reason'):
        contract['abstain_reason'] = 'Bukti pada konteks tidak cukup untuk memutuskan.'
    return contract
