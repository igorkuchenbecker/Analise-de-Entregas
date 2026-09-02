import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Scatter,
  ScatterChart,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { DashboardChart } from "../types";

const DONUT_COLORS = ["#0F9D8A", "#E05A47", "#2058D2", "#D58B18", "#7A8794", "#6C5CE7"];

function formatValue(value: unknown, format = "number") {
  const number = Number(value);
  if (!Number.isFinite(number)) return String(value ?? "—");
  if (format === "percent") return `${number.toLocaleString("pt-BR", { maximumFractionDigits: 1 })}%`;
  if (format === "currency") return number.toLocaleString("pt-BR", { style: "currency", currency: "BRL", maximumFractionDigits: 2 });
  return number.toLocaleString("pt-BR", { maximumFractionDigits: format === "decimal" ? 1 : 0 });
}

function ChartTooltip({ active, payload, label }: { active?: boolean; payload?: Array<{ value: unknown; name: string; color: string; payload: Record<string, unknown> }>; label?: string }) {
  if (!active || !payload?.length) return null;
  return (
    <div className="chart-tooltip">
      <strong>{label ?? String(payload[0].payload.name ?? "")}</strong>
      {payload.map((item, index) => (
        <span key={`${item.name}-${index}`}><i style={{ background: item.color }} />{item.name}<b>{formatValue(item.value)}</b></span>
      ))}
    </div>
  );
}

export function ChartCard({ chart, featured = false }: { chart: DashboardChart; featured?: boolean }) {
  const primary = chart.series[0];
  const commonGrid = <CartesianGrid vertical={false} stroke="#DCE5EC" strokeDasharray="3 5" />;
  const commonTooltip = <Tooltip content={<ChartTooltip />} cursor={{ fill: "rgba(32,88,210,.05)" }} />;
  let visual;

  if (chart.type === "donut") {
    const total = chart.data.reduce((sum, row) => sum + Number(row[primary.key] ?? 0), 0);
    visual = (
      <div className="donut-wrap">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie data={chart.data} dataKey={primary.key} nameKey={chart.category_key} innerRadius="63%" outerRadius="84%" paddingAngle={2} stroke="none">
              {chart.data.map((_, index) => <Cell key={index} fill={DONUT_COLORS[index % DONUT_COLORS.length]} />)}
            </Pie>
            {commonTooltip}
            <Legend iconType="circle" iconSize={8} formatter={(value) => <span className="legend-label">{value}</span>} />
          </PieChart>
        </ResponsiveContainer>
        <div className="donut-center"><strong>{total.toLocaleString("pt-BR")}</strong><span>registros</span></div>
      </div>
    );
  } else if (chart.type === "horizontal_bar") {
    visual = (
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={chart.data} layout="vertical" margin={{ top: 4, right: 26, bottom: 4, left: 8 }}>
          {commonGrid}
          <XAxis type="number" axisLine={false} tickLine={false} tick={{ fill: "#6B7D8D", fontSize: 11 }} />
          <YAxis type="category" dataKey={chart.category_key} width={95} axisLine={false} tickLine={false} tick={{ fill: "#40586B", fontSize: 11 }} />
          {commonTooltip}
          <Bar dataKey={primary.key} name={primary.label} fill={primary.color} radius={[0, 5, 5, 0]} maxBarSize={28} />
        </BarChart>
      </ResponsiveContainer>
    );
  } else if (chart.type === "area") {
    visual = (
      <ResponsiveContainer width="100%" height="100%">
        <AreaChart data={chart.data} margin={{ top: 8, right: 12, bottom: 4, left: -16 }}>
          <defs><linearGradient id={`fill-${chart.id}`} x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor={primary.color} stopOpacity={0.28} /><stop offset="100%" stopColor={primary.color} stopOpacity={0.01} /></linearGradient></defs>
          {commonGrid}
          <XAxis dataKey={chart.category_key} axisLine={false} tickLine={false} minTickGap={28} tick={{ fill: "#6B7D8D", fontSize: 11 }} />
          <YAxis axisLine={false} tickLine={false} tick={{ fill: "#6B7D8D", fontSize: 11 }} />
          {commonTooltip}
          <Area type="monotone" dataKey={primary.key} name={primary.label} stroke={primary.color} strokeWidth={2.5} fill={`url(#fill-${chart.id})`} activeDot={{ r: 5 }} />
        </AreaChart>
      </ResponsiveContainer>
    );
  } else if (chart.type === "scatter") {
    visual = (
      <ResponsiveContainer width="100%" height="100%">
        <ScatterChart margin={{ top: 8, right: 20, bottom: 10, left: 0 }}>
          {commonGrid}
          <XAxis type="number" dataKey={chart.category_key} name={chart.category_key} axisLine={false} tickLine={false} tick={{ fill: "#6B7D8D", fontSize: 11 }} />
          <YAxis type="number" dataKey={primary.key} name={primary.label} axisLine={false} tickLine={false} tick={{ fill: "#6B7D8D", fontSize: 11 }} />
          {commonTooltip}
          <Scatter data={chart.data} fill={primary.color} fillOpacity={0.7} />
        </ScatterChart>
      </ResponsiveContainer>
    );
  } else if (chart.type === "line") {
    visual = (
      <ResponsiveContainer width="100%" height="100%"><LineChart data={chart.data} margin={{ top: 8, right: 12, bottom: 4, left: -16 }}>{commonGrid}<XAxis dataKey={chart.category_key} axisLine={false} tickLine={false} tick={{ fill: "#6B7D8D", fontSize: 11 }} /><YAxis axisLine={false} tickLine={false} tick={{ fill: "#6B7D8D", fontSize: 11 }} />{commonTooltip}{chart.series.map((series) => <Line key={series.key} type="monotone" dataKey={series.key} name={series.label} stroke={series.color} strokeWidth={2.5} dot={false} />)}</LineChart></ResponsiveContainer>
    );
  } else {
    visual = (
      <ResponsiveContainer width="100%" height="100%"><BarChart data={chart.data} margin={{ top: 8, right: 12, bottom: 8, left: -12 }}>{commonGrid}<XAxis dataKey={chart.category_key} axisLine={false} tickLine={false} minTickGap={16} tick={{ fill: "#6B7D8D", fontSize: 11 }} /><YAxis axisLine={false} tickLine={false} tick={{ fill: "#6B7D8D", fontSize: 11 }} />{commonTooltip}<Bar dataKey={primary.key} name={primary.label} fill={primary.color} radius={[5, 5, 1, 1]} maxBarSize={42} /></BarChart></ResponsiveContainer>
    );
  }

  return (
    <article className={`chart-card${featured ? " chart-card-featured" : ""}`}>
      <header><div><h3>{chart.title}</h3><p>{chart.description}</p></div><span className="chart-type">{chart.type.replace("_", " ")}</span></header>
      <div className="chart-stage">{visual}</div>
    </article>
  );
}
