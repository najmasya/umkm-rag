"""Antarmuka Streamlit untuk RAG regulasi UMKM."""
from types import SimpleNamespace

import streamlit as st

from src import rag
from src.retrieval import metadata
from src.retrieval.types import RETRIEVAL_MODES


@st.cache_resource(show_spinner=False)
def load_embedder(embedding, cpu_threads):
    return rag.embedder({'embedding': embedding, 'cpu_threads': cpu_threads})


def render_message(message):
    with st.chat_message(message['role']):
        if message.get('error'):
            st.error(message['content'])
        elif message['role'] == 'user':
            st.text(message['content'])
        else:
            st.markdown(message['content'])

        if sources := message.get('sources'):
            with st.expander(f'Dokumen rujukan ({len(sources)})'):
                for source in sources:
                    title = source.get('document_title') or source['doc_id']
                    st.text(f"{source['label']} {title}")
                    domain = metadata.DOMAIN_LABELS.get(source['domain'], source['domain']) if source.get('domain') else None
                    details = (source.get('chunk_id'), domain, source.get('issuing_institution'),
                               source.get('status_hukum'), source.get('publication_year'))
                    st.text(' | '.join(str(detail) for detail in details if detail))
                    if source.get('heading_path'):
                        st.text(str(source['heading_path']))
                    if source.get('source_path'):
                        st.text(str(source['source_path']))
                    st.text(source.get('excerpt', ''))


def main():
    st.set_page_config(page_title='Ruang Regulasi UMKM')
    st.caption('PENCARIAN DOKUMEN / UMKM')
    st.title('Ruang Regulasi UMKM')
    st.write('Tanyakan perizinan, ketenagakerjaan, atau aturan usaha. Periksa kutipan dokumen sebelum mengambil keputusan.')

    messages = st.session_state.setdefault('messages', [])
    with st.sidebar:
        st.header('Filter pencarian')
        mode = st.selectbox('Mode pencarian', RETRIEVAL_MODES, index=RETRIEVAL_MODES.index('hybrid'),
                            format_func=str.title)
        domain_options = ['Semua domain', *metadata.DOMAIN_LABELS.values()]
        domain_choice = st.selectbox('Domain', domain_options)
        domain = '' if domain_choice == 'Semua domain' else metadata.resolve_domain(domain_choice)
        topic = st.text_input('Topik', placeholder='Contoh: Ketenagakerjaan')
        instansi = st.text_input('Instansi', placeholder='Contoh: Kementerian Ketenagakerjaan')
        tahun = st.text_input('Tahun terbit', placeholder='Contoh: 2025')
        status = st.selectbox('Status hukum', ['', 'BERLAKU', 'BERLAKU_DIUBAH', 'TERHIMPUN'],
                              format_func=lambda value: value or 'Semua status')
        st.caption('Kosongkan filter untuk mencari semua dokumen. Topik dan status harus sama persis dengan metadata.')
        k = st.slider('Maksimum potongan dokumen', min_value=1, max_value=10, value=5)
        st.divider()
        st.button('Hapus riwayat chat', on_click=messages.clear, disabled=not messages)
        st.caption('Riwayat hanya disimpan dalam sesi ini. Tulis setiap pertanyaan dengan konteks yang lengkap.')

    if not messages:
        st.info('Contoh: Berapa upah minimum Provinsi Sumatera Barat tahun 2025?')

    for message in messages:
        render_message(message)

    question = (st.chat_input('Tulis pertanyaan tentang regulasi UMKM') or '').strip()
    if not question:
        return

    user_message = {'role': 'user', 'content': question}
    messages.append(user_message)
    render_message(user_message)

    try:
        with st.spinner('Mencari dokumen dan menyusun jawaban...'):
            args = SimpleNamespace(k=k, min_score=None, mode=mode, topic=topic, status_hukum=status,
                                   domain=domain, instansi=instansi, tahun=tahun)
            settings = rag.config(args)
            rag.check_index(settings)
            model = load_embedder(settings['embedding'], settings['cpu_threads']) if mode != 'keyword' else None
            hits, _ = rag.retrieve(settings, model, question, args)
            result = rag.generate(settings, question, hits)
            excerpts = {hit['payload']['chunk_id']: hit['payload']['content'] for hit in hits}
            cited = set() if result.get('abstained') else set(
                result.get('citation', {}).get('valid') or rag.citations.extract_labels(result['response'])
            )
            sources = [{**source, 'excerpt': excerpts[source['chunk_id']]}
                       for source in result.get('sources', []) if source['label'] in cited]
            reply = {'role': 'assistant', 'content': result['response'], 'sources': sources}
    except (OSError, ValueError, ImportError, RuntimeError) as exc:
        reply = {'role': 'assistant', 'content': f'Gagal memproses pertanyaan: {exc}', 'error': True}

    messages.append(reply)
    st.rerun()


if __name__ == '__main__':
    main()
