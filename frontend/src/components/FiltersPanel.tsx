import { Search, SlidersHorizontal, X } from "lucide-react";
import type { DashboardResponse, FilterRequest } from "../types";

interface Props {
  dashboard: DashboardResponse;
  value: FilterRequest;
  onChange: (filters: FilterRequest) => void;
}

export function FiltersPanel({ dashboard, value, onChange }: Props) {
  const customPeriod = value.date_start !== dashboard.dataset.date_min || value.date_end !== dashboard.dataset.date_max;
  const activeCount = Object.values(value.selections).filter((values) => values.length > 0).length + Number(Boolean(value.search)) + Number(customPeriod);

  function toggle(field: string, option: string) {
    const current = value.selections[field] ?? [];
    const next = current.includes(option) ? current.filter((item) => item !== option) : [...current, option];
    onChange({ ...value, page: 1, selections: { ...value.selections, [field]: next } });
  }

  function clear() {
    onChange({ date_start: dashboard.dataset.date_min, date_end: dashboard.dataset.date_max, selections: {}, search: "", page: 1, page_size: value.page_size });
  }

  return (
    <aside className="filters-panel">
      <div className="filter-title"><span><SlidersHorizontal size={16} /> Filtros</span>{activeCount > 0 && <button type="button" onClick={clear}>Limpar <X size={13} /></button>}</div>
      <label className="search-box"><Search size={15} /><input value={value.search} onChange={(event) => onChange({ ...value, search: event.target.value, page: 1 })} placeholder="Buscar nos dados" /></label>
      {dashboard.dataset.date_column && (
        <fieldset className="date-fields"><legend>Período</legend><label>De<input type="date" min={dashboard.dataset.date_min ?? undefined} max={dashboard.dataset.date_max ?? undefined} value={value.date_start ?? ""} onChange={(event) => onChange({ ...value, date_start: event.target.value || null, page: 1 })} /></label><label>Até<input type="date" min={dashboard.dataset.date_min ?? undefined} max={dashboard.dataset.date_max ?? undefined} value={value.date_end ?? ""} onChange={(event) => onChange({ ...value, date_end: event.target.value || null, page: 1 })} /></label></fieldset>
      )}
      {dashboard.filters.map((filter) => (
        <fieldset className="filter-group" key={filter.field}>
          <legend>{filter.label}</legend>
          <div className="filter-options">
            {filter.values.map((option) => {
              const checked = value.selections[filter.field]?.includes(option) ?? false;
              return <label key={option} className={checked ? "is-selected" : ""}><input type="checkbox" checked={checked} onChange={() => toggle(filter.field, option)} /><span>{option}</span></label>;
            })}
          </div>
        </fieldset>
      ))}
    </aside>
  );
}
