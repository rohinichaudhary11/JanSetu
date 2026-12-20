import { useQuery } from '@tanstack/react-query'

const API_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8001/api/v1'

async function getJson<T>(url: string): Promise<T> {
  const response = await fetch(url)
  if (!response.ok) throw new Error(`Analytics request failed (${response.status})`)
  return response.json() as Promise<T>
}

type Summary = { total: number; synthetic_data: boolean }
type HeatPoint = { locality: string; incident_count: number }

export function Analytics() {
  const data = useQuery<Summary>({ queryKey: ['analytics-summary'], queryFn: () => getJson(`${API_URL}/analytics/summary?city=Meerut`) })
  const heat = useQuery<HeatPoint[]>({ queryKey: ['analytics-heatmap'], queryFn: () => getJson(`${API_URL}/analytics/heatmap?city=Meerut`) })
  const max = Math.max(...(heat.data ?? []).map(item => item.incident_count), 1)
  const provenance = data.data?.synthetic_data ? 'SIMULATED DATA' : 'PERSISTED DATA'

  return <>
    <div className="panel">
      <div className="panel-heading"><div><h2>Analytics & Reports</h2><p>Evidence-backed operational summaries from persisted incidents.</p></div><span className="ready-tag">{data.isLoading ? 'LOADING' : data.isError ? 'UNAVAILABLE' : provenance}</span></div>
      <div className="kpi-grid"><div className="kpi-card"><span>Total incidents</span><strong>{data.data?.total ?? '-'}</strong></div><div className="kpi-card"><span>Localities mapped</span><strong>{heat.data?.length ?? '-'}</strong></div></div>
      <div className="readiness">{heat.data?.slice(0, 8).map(item => <div className="readiness-row" key={item.locality}><span>{item.locality}</span><div style={{ width: '45%' }}><div className="trend-bar" style={{ height: 12, width: `${item.incident_count / max * 100}%` }} /></div><b>{item.incident_count}</b></div>)}</div>
    </div>
    <div className="panel">
      <div className="panel-heading"><div><h2>Reports</h2><p>Downloadable operational artifacts.</p></div><span className="ready-tag">EXPORTS READY</span></div>
      <div className="readiness"><a className="readiness-row" href={`${API_URL}/analytics/incidents.csv`}><span className="check">↓</span><span>Incident dataset</span><b>CSV</b></a><a className="readiness-row" href={`${API_URL}/analytics/report.pdf`}><span className="check">↓</span><span>City incident report</span><b>PDF</b></a></div>
    </div>
  </>
}
