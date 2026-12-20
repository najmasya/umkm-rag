"""Antarmuka Streamlit untuk RAG dan Verifikasi Klaim Regulasi UMKM (Use Case C)."""
from datetime import date
from types import SimpleNamespace

import streamlit as st

from src import rag
from src.retrieval import metadata
from src.retrieval.types import RETRIEVAL_MODES

ASSISTANT_MODES = ('Verifikasi Klaim (Use Case C)', 'Tanya Jawab (Chat RAG)')
VERDICT_STYLE = {
    'SUPPORTED': ('SUPPORTED — Didukung dokumen', 'success'),
    'REFUTED': ('REFUTED — Dibantah dokumen', 'error'),
    'NOT_ENOUGH_EVIDENCE': ('NOT_ENOUGH_EVIDENCE — Bukti belum cukup', 'warning'),
}


@st.cache_resource(show_spinner=False)
def load_embedder(embedding, cpu_threads):
    return rag.embedder({'embedding': embedding, 'cpu_threads': cpu_threads})


def _format_evidence(entries):
    items = []
    for entry in entries or []:
        doc_id = entry.get('doc_id') or '-'
        pid = entry.get('passage_id') or '-'
        valid_time = entry.get('valid_time') or '-'
        items.append(f'{doc_id} / {pid} (berlaku: {valid_time})')
    return items


def render_contract(contract):
    final_verdict = contract.get('final_verdict', 'NOT_ENOUGH_EVIDENCE')
    label, style = VERDICT_STYLE.get(final_verdict, (final_verdict, 'warning'))
    as_of = contract.get('as_of') or '-'
    getattr(st, style)(f'**Verdict:** `{label}` | **as_of:** `{as_of}`')

    if contract.get('abstain_reason'):
        st.caption(f"Alasan abstain: {contract['abstain_reason']}")
    if contract.get('clarification_needed'):
        st.info(f"**Perlu klarifikasi:** {contract['clarification_needed']}")
    if flags := contract.get('verification_flags'):
        st.warning('Penanda verifikasi: ' + ', '.join(flags))

    for item in contract.get('atomic_claims') or []:
        cid = item.get('id', 'c?')
        cverdict = item.get('verdict', 'NOT_ENOUGH_EVIDENCE')
        st.markdown(f"- **[{cid}] `{cverdict}`** — {item.get('text', '')}")
        if item.get('rationale'):
            st.caption(f"  Alasan: {item['rationale']}")
        if ev_for := _format_evidence(item.get('evidence_for')):
            st.caption('  Bukti mendukung: ' + '; '.join(ev_for))
        if ev_against := _format_evidence(item.get('evidence_against')):
            st.caption('  Bukti membantah: ' + '; '.join(ev_against))


def render_message(message):
    with st.chat_message(message['role']):
        if message.get('error'):
            st.error(message['content'])
        elif message['role'] == 'user':
            st.text(message['content'])
        elif contract := message.get('contract'):
            render_contract(contract)
        else:
            st.markdown(message['content'])

        if sources := message.get('sources'):
            with st.expander(f'Dokumen rujukan ({len(sources)})'):
                for source in sources:
                    title = source.get('document_title') or source['doc_id']
                    st.text(f"{source['label']} {title}")
                    domain = metadata.DOMAIN_LABELS.get(source['domain'], source['domain']) if source.get('domain') else None
                    details = (source.get('chunk_id'), domain, source.get('issuing_institution'),
                               source.get('status_hukum'), source.get('effective_date'), source.get('publication_year'))
                    st.text(' | '.join(str(detail) for detail in details if detail))
                    if source.get('heading_path'):
                        st.text(str(source['heading_path']))
                    if source.get('source_path'):
                        st.text(str(source['source_path']))
                    st.text(source.get('excerpt', ''))


def _build_profile(skala, produk, nib, halal):
    profile = {}
    if skala and skala != 'Belum diisi':
        profile['skala_usaha'] = skala
    if produk.strip():
        profile['jenis_produk'] = produk.strip()
    if nib and nib != 'Belum diisi':
        profile['status_nib'] = nib
    if halal and halal != 'Belum diisi':
        profile['status_halal'] = halal
    return profile or None


def _cited_sources(result, hits):
    excerpts = {hit['payload']['chunk_id']: hit['payload']['content'] for hit in hits}
    if contract := result.get('contract'):
        cited_pids = set()
        for item in contract.get('atomic_claims') or []:
            for entry in (*(item.get('evidence_for') or []), *(item.get('evidence_against') or [])):
                if pid := entry.get('passage_id'):
                    cited_pids.add(pid)
        sources = result.get('sources') or []
        if cited_pids:
            sources = [s for s in sources if s.get('chunk_id') in cited_pids]
        return [{**s, 'excerpt': excerpts.get(s.get('chunk_id'), '')} for s in sources]

    cited = set() if result.get('abstained') else set(
        result.get('citation', {}).get('valid') or rag.citations.extract_labels(result.get('response', ''))
    )
    return [{**source, 'excerpt': excerpts.get(source['chunk_id'], '')}
            for source in result.get('sources', []) if source['label'] in cited]


def main():
    st.set_page_config(page_title='Ruang Regulasi UMKM', layout='wide')
    st.caption('TEMPORAL FACT-CHECKING & RAG / UMKM INDONESIA')
    st.title('Ruang Regulasi UMKM')
    st.write('Periksa klaim regulasi, perizinan, halal, label, dan pajak UMKM berdasarkan korpus dokumen resmi. '
             'Hasil merupakan informasi awal dan bukan keputusan resmi instansi.')

    messages = st.session_state.setdefault('messages', [])
    with st.sidebar:
        st.header('Mode & Verifikasi')
        assistant_mode = st.selectbox('Mode asisten', ASSISTANT_MODES, index=0)
        as_of_date = st.date_input('Tanggal acuan (as_of)', value=date.today())
        no_retrieval = st.checkbox('Tanpa retrieval (Baseline B0)', value=False,
                                   disabled=assistant_mode != ASSISTANT_MODES[0])

        st.header('Filter pencarian')
        mode = st.selectbox('Mode retrieval', RETRIEVAL_MODES, index=RETRIEVAL_MODES.index('hybrid'),
                            format_func=str.title)
        domain_options = ['Semua domain', *metadata.DOMAIN_LABELS.values()]
        domain_choice = st.selectbox('Domain', domain_options)
        domain = '' if domain_choice == 'Semua domain' else metadata.resolve_domain(domain_choice)
        topic = st.text_input('Topik', placeholder='Contoh: Ketenagakerjaan')
        instansi = st.text_input('Instansi', placeholder='Contoh: Kementerian Ketenagakerjaan')
        tahun = st.text_input('Tahun terbit', placeholder='Contoh: 2025')
        status = st.selectbox('Status hukum', ['', 'BERLAKU', 'BERLAKU_DIUBAH', 'TERHIMPUN'],
                              format_func=lambda value: value or 'Semua status')
        k = st.slider('Maksimum potongan dokumen', min_value=1, max_value=10, value=5)

        with st.expander('Profil UMKM (opsional)'):
            skala = st.selectbox('Skala usaha', ['Belum diisi', 'Mikro', 'Kecil', 'Menengah'])
            produk = st.text_input('Jenis produk', placeholder='Contoh: Sambal kemasan')
            nib = st.selectbox('Status NIB', ['Belum diisi', 'Sudah ada', 'Belum ada'])
            halal = st.selectbox('Status Halal', ['Belum diisi', 'Sudah ada', 'Belum ada'])

        st.divider()
        st.button('Hapus riwayat chat', on_click=messages.clear, disabled=not messages)
        st.caption('Riwayat hanya disimpan dalam sesi ini. Tulis setiap klaim atau pertanyaan dengan lengkap.')

    if not messages:
        st.info('Contoh klaim: "UMK bisa memakai jalur Self-Declare untuk sertifikasi halal." '
                'atau pertanyaan: "Apa syarat mengajukan sertifikasi halal?"')

    for message in messages:
        render_message(message)

    placeholder = ('Tulis klaim atau pertanyaan regulasi UMKM'
                   if assistant_mode == ASSISTANT_MODES[0]
                   else 'Tulis pertanyaan tentang regulasi UMKM')
    question = (st.chat_input(placeholder) or '').strip()
    if not question:
        return

    user_message = {'role': 'user', 'content': question}
    messages.append(user_message)
    render_message(user_message)

    try:
        with st.spinner('Memeriksa dokumen dan menyusun hasil...'):
            args = SimpleNamespace(k=k, min_score=None, mode=mode, topic=topic, status_hukum=status,
                                   domain=domain, instansi=instansi, tahun=tahun)
            settings = rag.config(args)
            if assistant_mode == ASSISTANT_MODES[0] and no_retrieval:
                hits = []
            else:
                rag.check_index(settings)
                model = load_embedder(settings['embedding'], settings['cpu_threads']) if mode != 'keyword' else None
                hits, _ = rag.retrieve(settings, model, question, args)

            if assistant_mode == ASSISTANT_MODES[0]:
                profile = _build_profile(skala, produk, nib, halal)
                result = rag.verify(
                    settings, question, hits,
                    as_of=as_of_date.isoformat(),
                    profile=profile,
                    require_evidence=not no_retrieval,
                )
                reply = {
                    'role': 'assistant',
                    'content': result['contract']['final_verdict'],
                    'contract': result['contract'],
                    'sources': _cited_sources(result, hits),
                }
            else:
                result = rag.generate(settings, question, hits)
                reply = {
                    'role': 'assistant',
                    'content': result['response'],
                    'sources': _cited_sources(result, hits),
                }
    except (OSError, ValueError, ImportError, RuntimeError) as exc:
        reply = {'role': 'assistant', 'content': f'Gagal memproses pertanyaan: {exc}', 'error': True}

    messages.append(reply)
    st.rerun()


if __name__ == '__main__':
    main()
