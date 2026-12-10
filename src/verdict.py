"""Kontrak output, agregasi verdict, dan validator Use Case C (Temporal Fact-Checking)."""
import json
import re
from datetime import date

VERDICTS = ('SUPPORTED', 'REFUTED', 'NOT_ENOUGH_EVIDENCE')
FORBIDDEN_LABELS = {'compliant', 'approved'}
THINK_BLOCK = re.compile(r'<think>.*?</think>', flags=re.S)
CODE_FENCE = re.compile(r'^```(?:json)?\s*|\s*```$', flags=re.I)


def normalize_as_of(as_of=None):
    """Normalisasi tanggal as_of ke format YYYY-MM-DD."""
    if as_of is None or not str(as_of).strip():
        return date.today().isoformat()
    text = str(as_of).strip()
    date.fromisoformat(text)
    return text


def aggregate_verdict(atomic_claims):
    """Turunkan final_verdict dari daftar atomic_claims secara deterministik."""
    if not atomic_claims:
        return 'NOT_ENOUGH_EVIDENCE'
    verdicts = [item.get('verdict') for item in atomic_claims]
    if any(verdict == 'REFUTED' for verdict in verdicts):
        return 'REFUTED'
    if all(verdict == 'SUPPORTED' for verdict in verdicts):
        return 'SUPPORTED'
    return 'NOT_ENOUGH_EVIDENCE'


def default_contract(claim, as_of, final_verdict='NOT_ENOUGH_EVIDENCE', abstain_reason=None,
                     clarification_needed=None, verification_flags=None, atomic_claims=None):
    """Bangun struktur kontrak output Use Case C yang lengkap."""
    return {
        'claim': claim,
        'as_of': normalize_as_of(as_of),
        'atomic_claims': atomic_claims or [],
        'final_verdict': final_verdict if final_verdict in VERDICTS else 'NOT_ENOUGH_EVIDENCE',
        'abstain_reason': abstain_reason,
        'clarification_needed': clarification_needed,
        'verification_flags': list(verification_flags or []),
    }


def extract_json_object(raw_text):
    """Ekstrak objek JSON pertama dari keluaran mentah model."""
    cleaned = THINK_BLOCK.sub('', raw_text or '').strip()
    cleaned = CODE_FENCE.sub('', cleaned).strip()
    if not cleaned:
        raise ValueError('Keluaran model kosong.')
    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError:
        start = cleaned.find('{')
        end = cleaned.rfind('}')
        if start == -1 or end == -1 or end <= start:
            raise ValueError('Keluaran model tidak memuat objek JSON.')
        parsed = json.loads(cleaned[start:end + 1])
    if not isinstance(parsed, dict):
        raise ValueError('Keluaran JSON harus berupa objek.')
    return parsed


def _source_lookup(sources):
    by_passage = {}
    by_label = {}
    for source in sources or []:
        passage_id = source.get('chunk_id') or source.get('passage_id')
        if passage_id:
            by_passage[passage_id] = source
        if source.get('label'):
            by_label[source['label']] = source
    return by_passage, by_label


def _ground_evidence(entries, by_passage, by_label):
    if not isinstance(entries, list):
        return [], 0
    grounded = []
    dropped = 0
    seen = set()
    for entry in entries:
        if not isinstance(entry, dict):
            dropped += 1
            continue
        pid = str(entry.get('passage_id') or entry.get('chunk_id') or '').strip()
        label = str(entry.get('label') or '').strip()
        matched = by_passage.get(pid) or by_label.get(label)
        if not matched:
            dropped += 1
            continue
        actual_pid = matched.get('chunk_id') or matched.get('passage_id')
        if actual_pid in seen:
            continue
        seen.add(actual_pid)
        grounded.append({
            'doc_id': matched.get('doc_id') or entry.get('doc_id'),
            'passage_id': actual_pid,
            'version': str(entry.get('version') or matched.get('publication_year') or matched.get('status_hukum') or ''),
            'valid_time': str(entry.get('valid_time') or matched.get('effective_date') or ''),
        })
    return grounded, dropped


def _sanitize_verdict(value):
    text = str(value or '').strip()
    if text.casefold() in FORBIDDEN_LABELS or text not in VERDICTS:
        return 'NOT_ENOUGH_EVIDENCE'
    return text


def finalize_verification(raw_text, claim, as_of, sources, require_evidence=True):
    """Validasi keluaran JSON verifier dan pastikan sitasi grounded pada sources."""
    normalized_date = normalize_as_of(as_of)
    by_passage, by_label = _source_lookup(sources)
    if require_evidence and not by_passage:
        contract = default_contract(
            claim, normalized_date,
            final_verdict='NOT_ENOUGH_EVIDENCE',
            abstain_reason='Tidak ada dokumen pendukung yang ditemukan dari retrieval.',
        )
        return contract, {'valid_json': True, 'grounded': True, 'dropped_evidence': 0, 'abstained': True}

    try:
        parsed = extract_json_object(raw_text)
    except (ValueError, json.JSONDecodeError) as exc:
        contract = default_contract(
            claim, normalized_date,
            final_verdict='NOT_ENOUGH_EVIDENCE',
            abstain_reason=f'Format keluaran model tidak valid: {exc}',
        )
        return contract, {'valid_json': False, 'grounded': False, 'dropped_evidence': 0, 'abstained': True}

    raw_claims = parsed.get('atomic_claims')
    if not isinstance(raw_claims, list) or not raw_claims:
        raw_claims = [{'id': 'c1', 'text': claim, 'verdict': parsed.get('final_verdict', 'NOT_ENOUGH_EVIDENCE'),
                       'evidence_for': [], 'evidence_against': [], 'rationale': ''}]

    atomic_claims = []
    total_dropped = 0
    downgraded = False
    for index, item in enumerate(raw_claims, 1):
        if not isinstance(item, dict):
            continue
        verdict = _sanitize_verdict(item.get('verdict'))
        ev_for, dropped_for = _ground_evidence(item.get('evidence_for'), by_passage, by_label)
        ev_against, dropped_against = _ground_evidence(item.get('evidence_against'), by_passage, by_label)
        total_dropped += dropped_for + dropped_against

        if require_evidence:
            if verdict == 'SUPPORTED' and not ev_for:
                verdict = 'NOT_ENOUGH_EVIDENCE'
                downgraded = True
            elif verdict == 'REFUTED' and not ev_against:
                verdict = 'NOT_ENOUGH_EVIDENCE'
                downgraded = True

        atomic_claims.append({
            'id': str(item.get('id') or f'c{index}'),
            'text': str(item.get('text') or claim).strip(),
            'verdict': verdict,
            'evidence_for': ev_for,
            'evidence_against': ev_against,
            'rationale': str(item.get('rationale') or '').strip(),
        })

    final_verdict = aggregate_verdict(atomic_claims)
    abstain_reason = parsed.get('abstain_reason')
    if final_verdict == 'NOT_ENOUGH_EVIDENCE' and not abstain_reason:
        abstain_reason = (
            'Klaim diturunkan ke NOT_ENOUGH_EVIDENCE karena bukti sitasi tidak valid atau tidak ditemukan di konteks.'
            if downgraded else 'Bukti dalam dokumen yang dirujuk belum cukup.'
        )
    elif final_verdict != 'NOT_ENOUGH_EVIDENCE':
        abstain_reason = None

    flags = [str(flag) for flag in (parsed.get('verification_flags') or []) if str(flag).strip()]
    clarification = parsed.get('clarification_needed')
    if clarification is not None:
        clarification = str(clarification).strip() or None

    contract = default_contract(
        claim=str(parsed.get('claim') or claim).strip(),
        as_of=normalized_date,
        final_verdict=final_verdict,
        abstain_reason=abstain_reason,
        clarification_needed=clarification,
        verification_flags=flags,
        atomic_claims=atomic_claims,
    )
    meta = {
        'valid_json': True,
        'grounded': total_dropped == 0 and not downgraded,
        'dropped_evidence': total_dropped,
        'downgraded': downgraded,
        'abstained': final_verdict == 'NOT_ENOUGH_EVIDENCE',
    }
    return contract, meta
