import { useEffect, useRef, useState } from "react";
import { AlertTriangle, CheckCircle2, Download, FileCheck2, Info, LoaderCircle, Route, TableProperties } from "lucide-react";
import { analyze, exportRows } from "../api";
import type { DashboardResponse, FilterRequest, Tone } from "../types";
import { ChartCard } from "./ChartCard";
import { DataTable } from "./DataTable";
import { FiltersPanel } from "./FiltersPanel";

const toneIcon: Record<Tone, typeof Info> = { neutral: Info, positive: CheckCircle2, warning: AlertTriangle, negative: AlertTriangle };

function initialFilters(dashboard: DashboardResponse): FilterRequest {
  return { date_start: dashboard.dataset.date_min, date_end: dashboard.dataset.date_max, selections: {}, search: "", page: 1, page_size: 25 };
}

export function Dashboard({ initial, onChange }: { initial: DashboardResponse; onChange: (dashboard: DashboardResponse) => void }) {
  const [dashboard, setDashboard] = useState(initial);
  const [filters, setFilters] = useState<FilterRequest>(() => initialFilters(initial));
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const firstRun = useRef(true);

  useEffect(() => {
    if (firstRun.current) { firstRun.current = false; return; }
    const controller = new AbortController();
    const timer = window.setTimeout(async () => {
      setRefreshing(true);
      try {
        const next = await analyze(dashboard.dataset.id, filters, controller.signal);
        setDashboard(next);
        onChange(next);
        setError(null);
      } catch (caught) {
        if ((caught as Error).name !== "AbortError") setError(caught instanceof Error ? caught.message : "Falha ao atualizar o painel.");
      } finally {
        setRefreshing(false);
      }
    }, 260);
    return () => { window.clearTimeout(timer); controller.abort(); };
  }, [filters]); // dataset id is stable for the lifetime of this view

  async function download() {
    try { await exportRows(dashboard.dataset.id, filters, dashboard.dataset.name); }
    catch (caught) { setError(caught instanceof Error ? caught.message : "Falha ao exportar."); }
  }

  return (
    <main className="dashboard-page">
      <section className="dashboard-heading">
        <div><span className="eyebrow"><Route size={14} /> {dashboard.dataset.mode === "logistics" ? "OPERAÇÃO LOGÍSTICA" : "ANÁLISE AUTOMÁTICA"}</span><h1>{dashboard.dataset.mode === "logistics" ? "Painel de entregas" : "Painel da planilha"}</h1><p>{dashboard.dataset.name} · aba {dashboard.dataset.sheet}</p></div>
        <button className="button button-primary" type="button" onClick={download}><Download size={16} /> Exportar recorte</button>
      </section>

      <section className="route-rail" aria-label="Estado do processamento">
        <div className="rail-node is-complete"><FileCheck2 size={16} /><span><strong>Fonte lida</strong><small>{dashboard.dataset.total_rows.toLocaleString("pt-BR")} linhas</small></span></div><i />
        <div className="rail-node is-complete"><TableProperties size={16} /><span><strong>Campos interpretados</strong><small>{dashboard.dataset.mappings.length} reconhecidos</small></span></div><i />
        <div className={`rail-node ${refreshing ? "is-loading" : "is-complete"}`}>{refreshing ? <LoaderCircle size={16} /> : <CheckCircle2 size={16} />}<span><strong>{refreshing ? "Atualizando" : "Painel pronto"}</strong><small>{dashboard.visible_rows.toLocaleString("pt-BR")} linhas visíveis</small></span></div>
      </section>

      {error && <div className="dashboard-error" role="alert">{error}</div>}
      <div className="dashboard-layout">
        <FiltersPanel dashboard={dashboard} value={filters} onChange={setFilters} />
        <div className={`dashboard-content${refreshing ? " is-refreshing" : ""}`}>
          <section className="metric-band" aria-label="Indicadores principais">
            {dashboard.metrics.map((metric) => <article key={metric.id} data-tone={metric.tone}><span>{metric.label}</span><strong>{metric.formatted}</strong><small>{metric.helper}</small></article>)}
          </section>

          {dashboard.charts.length > 0 ? <section className="charts-grid">{dashboard.charts.map((chart, index) => <ChartCard key={chart.id} chart={chart} featured={index === 0} />)}</section> : <div className="empty-state"><TableProperties size={24} /><strong>Não há dados suficientes para gráficos neste recorte.</strong><span>Revise os filtros ou carregue uma base com mais valores preenchidos.</span></div>}

          <DataTable table={dashboard.table} onPage={(page) => setFilters({ ...filters, page })} />
        </div>

        <aside className="signals-panel">
          <header><span className="section-kicker">LEITURA RÁPIDA</span><h2>Sinais do recorte</h2></header>
          <div className="signals-list">{dashboard.insights.map((insight, index) => { const Icon = toneIcon[insight.tone]; return <article key={`${insight.title}-${index}`} data-tone={insight.tone}><Icon size={17} /><div><strong>{insight.title}</strong><p>{insight.description}</p></div></article>; })}</div>
          <details className="lineage-panel"><summary>Como a planilha foi interpretada</summary><div><p><b>{dashboard.dataset.total_columns}</b> colunas preservadas · <b>{dashboard.dataset.mappings.length}</b> papéis reconhecidos.</p>{dashboard.dataset.warnings.map((warning) => <p className="lineage-warning" key={warning}>{warning}</p>)}<ul>{dashboard.dataset.mappings.slice(0, 10).map((mapping) => <li key={mapping.field}><span>{mapping.source_column}</span><i>→</i><strong>{mapping.field.replaceAll("_", " ")}</strong><small>{Math.round(mapping.confidence * 100)}%</small></li>)}</ul></div></details>
        </aside>
      </div>
    </main>
  );
}
