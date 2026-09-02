import { ChevronLeft, ChevronRight } from "lucide-react";
import type { DataTableResponse } from "../types";

function display(value: unknown, kind: string) {
  if (value == null || value === "") return "—";
  if (kind === "date") return new Intl.DateTimeFormat("pt-BR").format(new Date(String(value)));
  if (kind === "number") return Number(value).toLocaleString("pt-BR", { maximumFractionDigits: 2 });
  if (kind === "boolean") return value ? "Sim" : "Não";
  return String(value);
}

export function DataTable({ table, onPage }: { table: DataTableResponse; onPage: (page: number) => void }) {
  const columns = table.columns.slice(0, 9);
  const pages = Math.max(1, Math.ceil(table.total / table.page_size));
  return (
    <section className="data-section">
      <header><div><span className="section-kicker">REGISTROS</span><h2>Dados que sustentam o painel</h2></div><span>{table.total.toLocaleString("pt-BR")} linhas no recorte</span></header>
      <div className="table-scroll"><table><thead><tr>{columns.map((column) => <th key={column.key}>{column.label}</th>)}</tr></thead><tbody>{table.rows.map((row, index) => <tr key={index}>{columns.map((column) => <td key={column.key} title={display(row[column.key], column.kind)}>{display(row[column.key], column.kind)}</td>)}</tr>)}</tbody></table></div>
      <footer><span>Página {table.page} de {pages}</span><div><button type="button" aria-label="Página anterior" disabled={table.page <= 1} onClick={() => onPage(table.page - 1)}><ChevronLeft size={16} /></button><button type="button" aria-label="Próxima página" disabled={table.page >= pages} onClick={() => onPage(table.page + 1)}><ChevronRight size={16} /></button></div></footer>
    </section>
  );
}
