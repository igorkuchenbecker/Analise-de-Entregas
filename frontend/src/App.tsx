import { useState } from "react";
import { DatabaseZap, RotateCcw } from "lucide-react";
import { loadSample, uploadWorkbook } from "./api";
import { Dashboard } from "./components/Dashboard";
import { UploadScreen } from "./components/UploadScreen";
import type { DashboardResponse } from "./types";

export default function App() {
  const [dashboard, setDashboard] = useState<DashboardResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function run(task: () => Promise<DashboardResponse>) {
    setLoading(true);
    setError(null);
    try {
      setDashboard(await task());
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Não foi possível ler a planilha.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="app-shell">
      <header className="topbar">
        <button className="brand" type="button" onClick={() => setDashboard(null)} aria-label="Voltar ao início">
          <span className="brand-mark" aria-hidden="true"><DatabaseZap size={19} /></span>
          <span><strong>Rota Dados</strong><small>análise operacional</small></span>
        </button>
        {dashboard && (
          <button className="button button-quiet" type="button" onClick={() => setDashboard(null)}>
            <RotateCcw size={16} /> Trocar planilha
          </button>
        )}
      </header>

      {dashboard ? (
        <Dashboard initial={dashboard} onChange={setDashboard} />
      ) : (
        <UploadScreen
          error={error}
          loading={loading}
          onFile={(file) => run(() => uploadWorkbook(file))}
          onSample={() => run(loadSample)}
        />
      )}
    </div>
  );
}
