"""Antarmuka Streamlit untuk RAG regulasi UMKM."""
from types import SimpleNamespace

import streamlit as st

from src import rag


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
                    title = source['document_title'] or source['doc_id']
                    st.text(f"{source['label']} {title}")
                    details = (source['chunk_id'], source['status_hukum'], source['publication_year'])
                    st.text(' | '.join(str(detail) for detail in details if detail is not None))
                    if source['heading_path']:
                        st.text(str(source['heading_path']))
                    if source['source_path']:
                        st.text(str(source['source_path']))
                    st.text(source['excerpt'])


def main():
    st.set_page_config(page_title='Ruang Regulasi UMKM')
    st.caption('PENCARIAN DOKUMEN / UMKM')
    st.title('Ruang Regulasi UMKM')
    st.write('Tanyakan perizinan, ketenagakerjaan, atau aturan usaha. Periksa kutipan dokumen sebelum mengambil keputusan.')

    messages = st.session_state.setdefault('messages', [])
    with st.sidebar:
        st.header('Filter pencarian')
        topic = st.text_input('Topik', placeholder='Contoh: Ketenagakerjaan')
        status = st.text_input('Status hukum', placeholder='Contoh: BERLAKU')
        st.caption('Kosongkan untuk mencari semua dokumen. Isian harus sama persis dengan metadata dokumen.')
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
            args = SimpleNamespace(k=k, min_score=None, topic=topic, status_hukum=status)
            settings = rag.config(args)
            rag.check_index(settings)
            model = load_embedder(settings['embedding'], settings['cpu_threads'])
            hits, _ = rag.retrieve(settings, model, question, args)
            result = rag.generate(settings, question, hits)
            excerpts = {hit['payload']['chunk_id']: hit['payload']['content'] for hit in hits}
            sources = [{**source, 'excerpt': excerpts[source['chunk_id']]} for source in result['sources']]
            reply = {'role': 'assistant', 'content': result['response'], 'sources': sources}
    except (OSError, ValueError, ImportError, RuntimeError) as exc:
        reply = {'role': 'assistant', 'content': f'Gagal memproses pertanyaan: {exc}', 'error': True}

    messages.append(reply)
    st.rerun()


if __name__ == '__main__':
    main()
