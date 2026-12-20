import { useState } from 'react';

const API_BASE = 'http://127.0.0.1:8000';

const SAMPLE_QUESTIONS = [
  'Berapa tarif PPh final untuk UMKM?',
  'Bagaimana cara mendapatkan sertifikat halal self-declare?',
  'Apa syarat pengajuan KUR Mikro untuk UMKM?',
  'Berapa UMK Kota Yogyakarta tahun 2025?',
];

export default function App() {
  const [question, setQuestion] = useState('');
  const [mode, setMode] = useState('hybrid');
  const [domain, setDomain] = useState('');
  const [k, setK] = useState(3);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState(null);

  async function handleSubmit(e, customQuestion) {
    if (e) e.preventDefault();
    const q = (customQuestion ?? question).trim();
    if (!q) return;

    setLoading(true);
    setError('');
    try {
      const res = await fetch(`${API_BASE}/api/ask`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question: q, k: Number(k), mode, domain, generate: true }),
      });
      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.detail || 'Terjadi kesalahan pada server.');
      }
      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="app-container">
      <header className="hero">
        <h1>Sistem Informasi Terintegrasi UMKM Berbasis RAG</h1>
        <p>Asisten Kepatuhan Regulasi UMKM Indonesia (372 Dokumen Resmi &amp; 23.756 Chunks)</p>
      </header>

      <div className="controls">
        <label className="control-group">
          <span>Mode Retrieval:</span>
          <select value={mode} onChange={(e) => setMode(e.target.value)}>
            <option value="hybrid">Hybrid (Dense + BM25)</option>
            <option value="dense">Dense (E5)</option>
            <option value="keyword">Keyword (BM25)</option>
          </select>
        </label>

        <label className="control-group">
          <span>Domain:</span>
          <select value={domain} onChange={(e) => setDomain(e.target.value)}>
            <option value="">Semua Domain</option>
            <option value="pajak">Perpajakan</option>
            <option value="ketenagakerjaan">Ketenagakerjaan &amp; UMR</option>
            <option value="halal">Sertifikasi Halal</option>
            <option value="bpom">Pangan &amp; BPOM</option>
            <option value="legalitas">Legalitas &amp; OSS-RBA</option>
            <option value="pembiayaan">Pembiayaan &amp; KUR</option>
            <option value="ekspor">Ekspor</option>
          </select>
        </label>

        <label className="control-group">
          <span>Top-K:</span>
          <select value={k} onChange={(e) => setK(e.target.value)}>
            <option value={2}>2</option>
            <option value={3}>3</option>
            <option value={5}>5</option>
          </select>
        </label>
      </div>

      <form className="query-form" onSubmit={handleSubmit}>
        <input
          type="text"
          className="query-input"
          placeholder="Tanyakan regulasi UMKM (misal: Berapa tarif PPh final untuk UMKM?)"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
        />
        <button type="submit" className="submit-btn" disabled={loading}>
          {loading ? 'Memproses...' : 'Tanya RAG'}
        </button>
      </form>

      <div className="samples">
        {SAMPLE_QUESTIONS.map((q) => (
          <button
            key={q}
            type="button"
            className="sample-chip"
            onClick={() => {
              setQuestion(q);
              handleSubmit(null, q);
            }}
          >
            {q}
          </button>
        ))}
      </div>

      {error && <div className="error-box">Error: {error}</div>}

      {result && (
        <>
          <section className="card">
            <h2>Jawaban AI (Qwen2.5-1.5B)</h2>
            <p className="answer-text">
              {result.answer || 'Tidak ada jawaban yang dihasilkan.'}
            </p>
          </section>

          <section className="card">
            <h2>Dokumen Rujukan ({result.sources.length})</h2>
            {result.sources.map((src) => (
              <div key={src.chunk_id || src.rank} className="source-item">
                <div className="source-header">
                  <span className="badge">
                    #{src.rank} • {src.doc_id}
                  </span>
                  <span className="badge">Score: {src.score}</span>
                </div>
                <div className="source-title">{src.title || src.source_file}</div>
                {src.section && <div className="source-section">{src.section}</div>}
                <div className="source-content">{src.content}</div>
              </div>
            ))}
          </section>
        </>
      )}
    </div>
  );
}
