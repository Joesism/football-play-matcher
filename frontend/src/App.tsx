import { useState, useRef, useCallback } from "react";

const API = "http://127.0.0.1:8000";

const styles = `
  @import url('https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@400;600;700;900&family=Barlow:wght@400;500;600&display=swap');

  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

  :root {
    --verde: #00E676;
    --verde-dark: #00C853;
    --naranja: #FF6D00;
    --rojo: #FF1744;
    --bg: #0A0A0A;
    --bg2: #111111;
    --bg3: #1A1A1A;
    --bg4: #222222;
    --txt: #F5F5F5;
    --txt2: #9E9E9E;
    --border: rgba(255,255,255,0.08);
  }

  body {
    background: var(--bg);
    color: var(--txt);
    font-family: 'Barlow', sans-serif;
    min-height: 100vh;
    overflow-x: hidden;
  }

  .app {
    max-width: 1100px;
    margin: 0 auto;
    padding: 0 24px 80px;
  }

  /* HEADER */
  .header {
    padding: 32px 0 48px;
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    border-bottom: 1px solid var(--border);
    margin-bottom: 48px;
  }

  .logo {
    font-family: 'Barlow Condensed', sans-serif;
    font-weight: 900;
    font-size: 36px;
    letter-spacing: -0.5px;
    line-height: 1;
    color: var(--txt);
  }

  .logo span {
    color: var(--verde);
    display: block;
    font-size: 13px;
    font-weight: 600;
    letter-spacing: 3px;
    text-transform: uppercase;
    color: var(--txt2);
    margin-bottom: 4px;
  }

  .status-dot {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 13px;
    color: var(--txt2);
  }

  .dot {
    width: 8px; height: 8px;
    border-radius: 50%;
    background: var(--verde);
    animation: pulse 2s ease-in-out infinite;
  }

  @keyframes pulse {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.5; transform: scale(0.8); }
  }

  /* UPLOAD ZONE */
  .upload-section { margin-bottom: 40px; }

  .section-label {
    font-family: 'Barlow Condensed', sans-serif;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 3px;
    text-transform: uppercase;
    color: var(--txt2);
    margin-bottom: 16px;
  }

  .upload-zone {
    border: 2px dashed var(--border);
    border-radius: 12px;
    padding: 56px 32px;
    text-align: center;
    cursor: pointer;
    transition: all 0.2s;
    background: var(--bg2);
    position: relative;
    overflow: hidden;
  }

  .upload-zone::before {
    content: '';
    position: absolute;
    inset: 0;
    background: radial-gradient(ellipse at center, rgba(0,230,118,0.04) 0%, transparent 70%);
    opacity: 0;
    transition: opacity 0.3s;
  }

  .upload-zone:hover::before,
  .upload-zone.drag::before { opacity: 1; }

  .upload-zone:hover,
  .upload-zone.drag {
    border-color: var(--verde);
    background: var(--bg3);
  }

  .upload-icon {
    width: 56px; height: 56px;
    margin: 0 auto 16px;
    border-radius: 50%;
    background: rgba(0,230,118,0.1);
    display: flex; align-items: center; justify-content: center;
  }

  .upload-icon svg { width: 28px; height: 28px; stroke: var(--verde); fill: none; stroke-width: 2; }

  .upload-title {
    font-family: 'Barlow Condensed', sans-serif;
    font-size: 22px;
    font-weight: 700;
    color: var(--txt);
    margin-bottom: 6px;
  }

  .upload-sub { font-size: 14px; color: var(--txt2); }

  .upload-sub strong { color: var(--verde); }

  /* TOLERANCIA */
  .controls {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 16px;
    margin-bottom: 32px;
  }

  .control-card {
    background: var(--bg2);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 20px;
  }

  .control-title {
    font-size: 12px;
    font-weight: 600;
    color: var(--txt2);
    text-transform: uppercase;
    letter-spacing: 1.5px;
    margin-bottom: 12px;
  }

  .tol-row {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .tol-row input[type=range] {
    flex: 1;
    -webkit-appearance: none;
    height: 4px;
    background: var(--bg4);
    border-radius: 2px;
    outline: none;
  }

  .tol-row input[type=range]::-webkit-slider-thumb {
    -webkit-appearance: none;
    width: 18px; height: 18px;
    border-radius: 50%;
    background: var(--verde);
    cursor: pointer;
    transition: transform 0.15s;
  }

  .tol-row input[type=range]::-webkit-slider-thumb:hover {
    transform: scale(1.2);
  }

  .tol-val {
    font-family: 'Barlow Condensed', sans-serif;
    font-size: 28px;
    font-weight: 900;
    color: var(--verde);
    min-width: 56px;
    text-align: right;
    line-height: 1;
  }

  .filter-btns {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
  }

  .filter-btn {
    padding: 7px 16px;
    border-radius: 20px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    border: 1px solid var(--border);
    background: transparent;
    color: var(--txt2);
    transition: all 0.15s;
    font-family: 'Barlow', sans-serif;
  }

  .filter-btn:hover { border-color: var(--verde); color: var(--verde); }
  .filter-btn.active { background: var(--verde); border-color: var(--verde); color: #000; }
  .filter-btn.active-gol { background: var(--naranja); border-color: var(--naranja); color: #fff; }
  .filter-btn.active-nogol { background: var(--bg4); border-color: var(--txt2); color: var(--txt); }

  /* BTN ANALIZAR */
  .btn-analizar {
    width: 100%;
    padding: 18px;
    background: var(--verde);
    color: #000;
    border: none;
    border-radius: 10px;
    font-family: 'Barlow Condensed', sans-serif;
    font-size: 20px;
    font-weight: 900;
    letter-spacing: 2px;
    text-transform: uppercase;
    cursor: pointer;
    transition: all 0.2s;
    margin-bottom: 40px;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 10px;
  }

  .btn-analizar:hover:not(:disabled) {
    background: var(--verde-dark);
    transform: translateY(-1px);
  }

  .btn-analizar:disabled {
    opacity: 0.4;
    cursor: not-allowed;
    transform: none;
  }

  /* VIDEO PREVIEW */
  .video-info {
    display: flex;
    align-items: center;
    gap: 12px;
    background: var(--bg3);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 14px 16px;
    margin-bottom: 16px;
  }

  .video-icon {
    width: 40px; height: 40px;
    border-radius: 8px;
    background: rgba(0,230,118,0.1);
    display: flex; align-items: center; justify-content: center;
    flex-shrink: 0;
  }

  .video-icon svg { width: 20px; height: 20px; stroke: var(--verde); fill: none; stroke-width: 2; }
  .video-name { font-weight: 600; font-size: 14px; color: var(--txt); }
  .video-size { font-size: 12px; color: var(--txt2); }

  /* LOADING */
  .loading-box {
    background: var(--bg2);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 40px;
    text-align: center;
    margin-bottom: 32px;
  }

  .spinner {
    width: 48px; height: 48px;
    border: 3px solid var(--bg4);
    border-top-color: var(--verde);
    border-radius: 50%;
    animation: spin 0.8s linear infinite;
    margin: 0 auto 16px;
  }

  @keyframes spin { to { transform: rotate(360deg); } }

  .loading-title {
    font-family: 'Barlow Condensed', sans-serif;
    font-size: 20px;
    font-weight: 700;
    color: var(--txt);
    margin-bottom: 6px;
  }

  .loading-sub { font-size: 14px; color: var(--txt2); }

  .progress-bar {
    height: 3px;
    background: var(--bg4);
    border-radius: 2px;
    margin-top: 20px;
    overflow: hidden;
  }

  .progress-fill {
    height: 100%;
    background: var(--verde);
    border-radius: 2px;
    animation: progress 3s ease-in-out infinite;
  }

  @keyframes progress {
    0% { width: 0%; }
    60% { width: 85%; }
    100% { width: 95%; }
  }

  /* RESULTADOS */
  .results-header {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    margin-bottom: 24px;
  }

  .results-title {
    font-family: 'Barlow Condensed', sans-serif;
    font-size: 32px;
    font-weight: 900;
    color: var(--txt);
  }

  .results-title span { color: var(--verde); }

  .results-meta { font-size: 13px; color: var(--txt2); }

  .results-group { margin-bottom: 32px; }

  .group-label {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 14px;
  }

  .group-badge {
    font-family: 'Barlow Condensed', sans-serif;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 2px;
    text-transform: uppercase;
    padding: 4px 12px;
    border-radius: 4px;
  }

  .badge-gol { background: rgba(255,109,0,0.15); color: var(--naranja); }
  .badge-nogol { background: rgba(158,158,158,0.12); color: var(--txt2); }

  .group-count { font-size: 13px; color: var(--txt2); }

  .results-list { display: flex; flex-direction: column; gap: 10px; }

  .result-card {
    background: var(--bg2);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 16px 20px;
    display: flex;
    align-items: center;
    gap: 16px;
    transition: all 0.2s;
    animation: fadeUp 0.3s ease both;
  }

  @keyframes fadeUp {
    from { opacity: 0; transform: translateY(12px); }
    to { opacity: 1; transform: translateY(0); }
  }

  .result-card:hover {
    border-color: rgba(255,255,255,0.15);
    background: var(--bg3);
    transform: translateX(4px);
  }

  .sim-block { width: 60px; flex-shrink: 0; text-align: center; }

  .sim-num {
    font-family: 'Barlow Condensed', sans-serif;
    font-size: 28px;
    font-weight: 900;
    line-height: 1;
  }

  .sim-high { color: var(--verde); }
  .sim-mid { color: var(--naranja); }
  .sim-low { color: var(--txt2); }

  .sim-label { font-size: 10px; color: var(--txt2); letter-spacing: 1px; text-transform: uppercase; }

  .sim-bar-wrap {
    width: 60px;
    height: 3px;
    background: var(--bg4);
    border-radius: 2px;
    margin-top: 6px;
    overflow: hidden;
  }

  .sim-bar-fill {
    height: 100%;
    border-radius: 2px;
    transition: width 0.6s ease;
  }

  .bar-high { background: var(--verde); }
  .bar-mid { background: var(--naranja); }
  .bar-low { background: var(--txt2); }

  .mini-field {
    width: 80px; height: 52px;
    border-radius: 6px;
    overflow: hidden;
    flex-shrink: 0;
    background: #1a5c34;
  }

  .result-info { flex: 1; min-width: 0; }

  .result-titulo {
    font-family: 'Barlow Condensed', sans-serif;
    font-size: 17px;
    font-weight: 700;
    color: var(--txt);
    margin-bottom: 3px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .result-liga { font-size: 12px; color: var(--txt2); }

  .result-link {
    font-size: 12px;
    font-weight: 600;
    color: var(--verde);
    text-decoration: none;
    padding: 6px 14px;
    border: 1px solid rgba(0,230,118,0.3);
    border-radius: 6px;
    transition: all 0.15s;
    white-space: nowrap;
    flex-shrink: 0;
  }

  .result-link:hover {
    background: rgba(0,230,118,0.1);
    border-color: var(--verde);
  }

  /* EMPTY */
  .empty-box {
    background: var(--bg2);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 48px;
    text-align: center;
  }

  .empty-title {
    font-family: 'Barlow Condensed', sans-serif;
    font-size: 22px;
    font-weight: 700;
    color: var(--txt);
    margin-bottom: 8px;
  }

  .empty-sub { font-size: 14px; color: var(--txt2); }

  /* ERROR */
  .error-box {
    background: rgba(255,23,68,0.08);
    border: 1px solid rgba(255,23,68,0.25);
    border-radius: 10px;
    padding: 16px 20px;
    font-size: 14px;
    color: var(--rojo);
    margin-bottom: 24px;
  }
`;

function MiniField() {
  return (
    <svg width="80" height="52" viewBox="0 0 80 52" xmlns="http://www.w3.org/2000/svg">
      <rect width="80" height="52" fill="#1a5c34"/>
      <line x1="40" y1="0" x2="40" y2="52" stroke="rgba(255,255,255,0.2)" strokeWidth="0.8"/>
      <circle cx="40" cy="26" r="10" stroke="rgba(255,255,255,0.2)" strokeWidth="0.8" fill="none"/>
      <circle cx="18" cy="30" r="3.5" fill="#00E676" stroke="white" strokeWidth="1"/>
      <circle cx="28" cy="18" r="3.5" fill="#00E676" stroke="white" strokeWidth="1"/>
      <circle cx="10" cy="32" r="3.5" fill="#FF1744" stroke="white" strokeWidth="1"/>
      <circle cx="24" cy="36" r="3.5" fill="#FF1744" stroke="white" strokeWidth="1"/>
      <circle cx="22" cy="25" r="4" fill="#FF6D00" stroke="white" strokeWidth="1.2"/>
      <path d="M22 25 Q34 16 46 24" stroke="rgba(255,255,255,0.5)" strokeWidth="1" fill="none" strokeDasharray="2,2"/>
    </svg>
  );
}

function SimBar({ sim }) {
  const cls = sim >= 75 ? "high" : sim >= 60 ? "mid" : "low";
  return (
    <div className="sim-block">
      <div className={`sim-num sim-${cls}`}>{sim}%</div>
      <div className="sim-label">match</div>
      <div className="sim-bar-wrap">
        <div className={`sim-bar-fill bar-${cls}`} style={{ width: `${sim}%` }} />
      </div>
    </div>
  );
}

function ResultCard({ r, delay }) {
  return (
    <div className="result-card" style={{ animationDelay: `${delay}ms` }}>
      <SimBar sim={r.similitud} />
      <div className="mini-field"><MiniField /></div>
      <div className="result-info">
        <div className="result-titulo">{r.titulo}</div>
        <div className="result-liga">
  {r.liga} &middot; {r.plataforma}
  {r.estado === "verificado_auto" && (
    <span style={{
      marginLeft: "8px",
      fontSize: "10px",
      padding: "2px 8px",
      borderRadius: "10px",
      background: "rgba(0,230,118,0.1)",
      color: "#00E676",
      fontWeight: 600,
      letterSpacing: "1px",
      textTransform: "uppercase"
    }}>✓ verificado</span>
  )}
</div>
      </div>
      <a href={r.link} target="_blank" rel="noreferrer" className="result-link">
        Ver jugada →
      </a>
    </div>
  );
}

export default function App() {
  const [video, setVideo] = useState(null);
  const [tolerancia, setTolerancia] = useState(50);
  const [filtro, setFiltro] = useState("all");
  const [loading, setLoading] = useState(false);
  const [resultados, setResultados] = useState(null);
  const [framesAnalizados, setFramesAnalizados] = useState(0);
  const [error, setError] = useState(null);
  const [drag, setDrag] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  const handleFile = (f) => {
    if (f && f.type.startsWith("video/")) {
      setVideo(f);
      setResultados(null);
      setError(null);
    }
  };

  const handleDrop = useCallback((e) => {
    e.preventDefault();
    setDrag(false);
    handleFile(e.dataTransfer.files[0]);
  }, []);

  const analizar = async () => {
    if (!video) return;
    setLoading(true);
    setError(null);
    setResultados(null);
    try {
      const form = new FormData();
      form.append("video", video);
      const res = await fetch(`${API}/buscar?tolerancia=${tolerancia / 100}`, {
        method: "POST",
        body: form,
      });
      if (!res.ok) throw new Error(`Error ${res.status}`);
      const data = await res.json();
      setFramesAnalizados(data.frames_analizados);
      setResultados(data.resultados);
    } catch (e) {
      setError("No se pudo conectar con el servidor. Verifica que la API esté corriendo en el puerto 8000.");
    } finally {
      setLoading(false);
    }
  };

  const getFiltered = () => {
    if (!resultados) return { con_gol: [], sin_gol: [] };
    if (filtro === "gol") return { con_gol: resultados.con_gol, sin_gol: [] };
    if (filtro === "nogol") return { con_gol: [], sin_gol: resultados.sin_gol };
    return resultados;
  };

  const filtered = getFiltered();
  const total = filtered.con_gol.length + filtered.sin_gol.length;

  return (
    <>
      <style>{styles}</style>
      <div className="app">
        <header className="header">
          <div className="logo">
            <span>AI Sports Analytics</span>
            Play Matcher
          </div>
          <div className="status-dot">
            <div className="dot" />
            API conectada
          </div>
        </header>

        <div className="upload-section">
          <div className="section-label">01 — Sube tu jugada</div>
          <div
            className={`upload-zone${drag ? " drag" : ""}`}
            onClick={() => inputRef.current.click()}
            onDragOver={(e) => { e.preventDefault(); setDrag(true); }}
            onDragLeave={() => setDrag(false)}
            onDrop={handleDrop}
          >
            <div className="upload-icon">
              <svg viewBox="0 0 24 24"><path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></svg>
            </div>
            <div className="upload-title">Arrastra tu video aquí</div>
            <div className="upload-sub">o haz clic para seleccionar &middot; <strong>MP4, MOV, AVI</strong></div>
            <input ref={inputRef} type="file" accept="video/*" style={{ display: "none" }}
              onChange={(e) => handleFile(e.target.files[0])} />
          </div>
        </div>

        {video && (
          <div className="video-info">
            <div className="video-icon">
              <svg viewBox="0 0 24 24"><polygon points="23 7 16 12 23 17 23 7"/><rect x="1" y="5" width="15" height="14" rx="2"/></svg>
            </div>
            <div>
              <div className="video-name">{video.name}</div>
              <div className="video-size">{(video.size / 1024 / 1024).toFixed(1)} MB</div>
            </div>
          </div>
        )}

        <div className="controls">
          <div className="control-card">
            <div className="control-title">Tolerancia de similitud</div>
            <div className="tol-row">
              <input type="range" min="10" max="100" value={tolerancia} step="1"
                onChange={(e) => setTolerancia(Number(e.target.value))} />
              <div className="tol-val">{tolerancia}%</div>
            </div>
          </div>
          <div className="control-card">
            <div className="control-title">Filtrar resultados</div>
            <div className="filter-btns">
              <button className={`filter-btn${filtro === "all" ? " active" : ""}`}
                onClick={() => setFiltro("all")}>Todas</button>
              <button className={`filter-btn${filtro === "gol" ? " active-gol" : ""}`}
                onClick={() => setFiltro("gol")}>Con gol</button>
              <button className={`filter-btn${filtro === "nogol" ? " active-nogol" : ""}`}
                onClick={() => setFiltro("nogol")}>Sin gol</button>
            </div>
          </div>
        </div>

        <button className="btn-analizar" onClick={analizar}
          disabled={!video || loading}>
          {loading ? "Analizando..." : "Analizar jugada"}
        </button>

        {error && <div className="error-box">{error}</div>}

        {loading && (
          <div className="loading-box">
            <div className="spinner" />
            <div className="loading-title">YOLOv8 procesando frames</div>
            <div className="loading-sub">Detectando jugadores y calculando vectores de movimiento...</div>
            <div className="progress-bar"><div className="progress-fill" /></div>
          </div>
        )}

        {resultados && !loading && (
          <>
            <div className="results-header">
              <div className="results-title">
                <span>{total}</span> jugadas encontradas
              </div>
              <div className="results-meta">{framesAnalizados} frames analizados</div>
            </div>

            {total === 0 ? (
              <div className="empty-box">
                <div className="empty-title">Sin resultados para esta tolerancia</div>
                <div className="empty-sub">Baja el slider de tolerancia para ver más jugadas</div>
              </div>
            ) : (
              <>
                {filtered.con_gol.length > 0 && (
                  <div className="results-group">
                    <div className="group-label">
                      <span className="group-badge badge-gol">Con gol</span>
                      <span className="group-count">{filtered.con_gol.length} jugadas</span>
                    </div>
                    <div className="results-list">
                      {filtered.con_gol.map((r, i) => <ResultCard key={i} r={r} delay={i * 50} />)}
                    </div>
                  </div>
                )}
                {filtered.sin_gol.length > 0 && (
                  <div className="results-group">
                    <div className="group-label">
                      <span className="group-badge badge-nogol">Sin gol</span>
                      <span className="group-count">{filtered.sin_gol.length} jugadas</span>
                    </div>
                    <div className="results-list">
                      {filtered.sin_gol.map((r, i) => <ResultCard key={i} r={r} delay={i * 50} />)}
                    </div>
                  </div>
                )}
              </>
            )}
          </>
        )}
      </div>
    </>
  );
}
