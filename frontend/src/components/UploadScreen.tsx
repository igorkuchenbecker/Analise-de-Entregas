import { useRef, useState } from "react";
import { ArrowRight, Check, FileSpreadsheet, ShieldCheck, Sparkles, UploadCloud } from "lucide-react";

interface Props {
  loading: boolean;
  error: string | null;
  onFile: (file: File) => void;
  onSample: () => void;
}

export function UploadScreen({ loading, error, onFile, onSample }: Props) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [dragging, setDragging] = useState(false);

  function accept(file?: File) {
    if (file) onFile(file);
  }

  return (
    <main className="upload-page">
      <section className="upload-copy">
        <span className="eyebrow"><Sparkles size={14} /> Excel entra. Decisão sai.</span>
        <h1>Sua operação,<br /><em>vista por inteiro.</em></h1>
        <p className="lead">Envie uma planilha e receba um painel pronto: indicadores, gargalos, tendências e dados filtráveis — sem configurar gráficos.</p>
        <div className="promise-row" aria-label="Recursos principais">
          <span><Check size={15} /> Colunas reconhecidas</span>
          <span><Check size={15} /> Valores preservados</span>
          <span><Check size={15} /> Análise automática</span>
        </div>
      </section>

      <section className="upload-workbench" aria-label="Enviar planilha">
        <div className="workbench-heading">
          <div><span className="step-label">PONTO DE PARTIDA</span><h2>Carregue a planilha</h2></div>
          <span className="file-badge">.XLSX / .XLS</span>
        </div>
        <input ref={inputRef} type="file" accept=".xlsx,.xls" hidden onChange={(event) => accept(event.target.files?.[0])} />
        <button
          className={`dropzone${dragging ? " is-dragging" : ""}`}
          type="button"
          disabled={loading}
          onClick={() => inputRef.current?.click()}
          onDragOver={(event) => { event.preventDefault(); setDragging(true); }}
          onDragLeave={() => setDragging(false)}
          onDrop={(event) => { event.preventDefault(); setDragging(false); accept(event.dataTransfer.files[0]); }}
        >
          <span className="dropzone-icon"><UploadCloud size={26} /></span>
          <strong>{loading ? "Interpretando sua base…" : "Arraste o Excel para cá"}</strong>
          <span>{loading ? "Isso pode levar alguns segundos" : "ou clique para escolher · até 25 MB"}</span>
          {loading && <span className="loading-track"><i /></span>}
        </button>
        {error && <div className="error-message" role="alert">{error}</div>}
        <div className="workbench-footer">
          <button className="sample-link" type="button" disabled={loading} onClick={onSample}>
            <FileSpreadsheet size={17} /> Explorar com a base de demonstração <ArrowRight size={15} />
          </button>
          <span><ShieldCheck size={15} /> Arquivo processado apenas em memória</span>
        </div>
      </section>

      <aside className="process-strip" aria-label="Como funciona">
        <div><span>01</span><strong>Leitura</strong><small>Abas, cabeçalhos e tipos</small></div>
        <i />
        <div><span>02</span><strong>Interpretação</strong><small>Campos e qualidade</small></div>
        <i />
        <div><span>03</span><strong>Painel</strong><small>KPIs, gráficos e filtros</small></div>
      </aside>
    </main>
  );
}
