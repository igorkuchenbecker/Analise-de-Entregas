import type { DashboardResponse, FilterRequest } from "./types";

async function readError(response: Response): Promise<string> {
  try {
    const payload = (await response.json()) as { detail?: string };
    return payload.detail ?? "Não foi possível concluir a análise.";
  } catch {
    return "Não foi possível concluir a análise.";
  }
}

async function parseDashboard(response: Response): Promise<DashboardResponse> {
  if (!response.ok) throw new Error(await readError(response));
  return response.json() as Promise<DashboardResponse>;
}

export async function uploadWorkbook(file: File): Promise<DashboardResponse> {
  const form = new FormData();
  form.append("file", file);
  return parseDashboard(await fetch("/api/datasets", { method: "POST", body: form }));
}

export async function loadSample(): Promise<DashboardResponse> {
  return parseDashboard(await fetch("/api/datasets/sample", { method: "POST" }));
}

export async function analyze(
  datasetId: string,
  filters: FilterRequest,
  signal?: AbortSignal,
): Promise<DashboardResponse> {
  return parseDashboard(await fetch(`/api/datasets/${datasetId}/analysis`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(filters),
    signal,
  }));
}

export async function exportRows(datasetId: string, filters: FilterRequest, filename: string): Promise<void> {
  const response = await fetch(`/api/datasets/${datasetId}/export`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(filters),
  });
  if (!response.ok) throw new Error(await readError(response));
  const blob = await response.blob();
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = `${filename.replace(/\.[^.]+$/, "")}-filtrado.csv`;
  anchor.click();
  URL.revokeObjectURL(url);
}
