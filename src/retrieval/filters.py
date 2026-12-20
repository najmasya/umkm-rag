"""Filter Qdrant untuk topik, status, domain, instansi, dan tahun."""
from src.retrieval import metadata

NO_MATCH = '__NO_MATCH__'
STATUS_VALUES = ('BERLAKU', 'BERLAKU_DIUBAH', 'TERHIMPUN')
STATUS_BY_CASEFOLD = {value.casefold(): value for value in STATUS_VALUES}


def _text(args, name):
    return str(getattr(args, name, '') or '').strip()


def resolve_status(value):
    text = str(value or '').strip()
    if not text:
        return ''
    return STATUS_BY_CASEFOLD.get(text.casefold(), text)


def chunk_matches(args, chunk):
    topic = _text(args, 'topic')
    if topic and chunk.get('topic') != topic:
        return False
    status = resolve_status(_text(args, 'status_hukum'))
    return not status or chunk.get('status_hukum') == status


def build_filter(args, documents=None):
    must = []
    topic = _text(args, 'topic')
    if topic:
        must.append({'key': 'topic', 'match': {'value': topic}})
    status = resolve_status(_text(args, 'status_hukum'))
    if status:
        must.append({'key': 'status_hukum', 'match': {'value': status}})

    allowed = metadata.doc_ids_for_filters(
        domain=_text(args, 'domain'),
        instansi=_text(args, 'instansi'),
        tahun=_text(args, 'tahun'),
        documents=documents,
    )
    if allowed is not None:
        must.append({'key': 'doc_id', 'match': {'any': sorted(allowed) or [NO_MATCH]}})
    return ({'must': must} if must else None), allowed
