import { useEffect, useMemo, useState } from "react";
import { Activity, AlertCircle, ArrowDownRight, ArrowUpRight, Box, Check, ChevronDown, ChevronRight, Clock3, Command, Database, ExternalLink, Filter, Layers3, LoaderCircle, RefreshCw, Search, Server, ShieldCheck, Zap } from "lucide-react";

type Trace = { trace_id: string; name: string; started_at: string; finished_at: string | null; status: string; event_count: number };
type Analytics = { total_traces:number; total_events:number; successful_traces:number; failed_traces:number; running_traces:number; success_rate:number; failure_rate:number; avg_event_duration_ms:number; errors_by_type:{type:string;count:number}[]; slowest_tools:{name:string;calls:number;avg_duration_ms:number;max_duration_ms:number}[] };
type Event = { event_id: string; event_type: string; name: string; timestamp: string; status: string; input?: unknown; output?: unknown; error?: Record<string,string> | null; duration_ms?: number | null; metadata?: Record<string,unknown>; capability_type?: "skill" | "mcp_tool" | "connector" | "tool" | "model" | null; provider?: string | null; model?: string | null };
type TraceDetail = Trace & { events: Event[] };
const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";
const time = (v: string | null) => v ? new Date(v).toLocaleString([], { month:"short", day:"2-digit", hour:"2-digit", minute:"2-digit", second:"2-digit" }) : "—";
const duration = (events: Event[]) => events.reduce((n,e)=>n+(e.duration_ms || 0),0);
const shortId = (id:string) => id.length > 18 ? id.slice(0,8)+"…"+id.slice(-5) : id;

export default function App() {
  const [traces,setTraces] = useState<Trace[]>([]);
  const [analytics,setAnalytics] = useState<Analytics | null>(null);
  const [selected,setSelected] = useState<TraceDetail | null>(null);
  const [query,setQuery] = useState("");
  const [filter,setFilter] = useState("all");
  const [loading,setLoading] = useState(true);
  const [error,setError] = useState("");
  const [refreshing,setRefreshing] = useState(false);
  const load = async () => {
    setRefreshing(true); setError("");
    try { const [r,a]=await Promise.all([fetch(`${API}/api/v1/traces?limit=200`),fetch(`${API}/api/v1/analytics/summary?limit=200`)]); if(!r.ok) throw new Error(`API returned ${r.status}`); const data:Trace[]=await r.json(); setTraces(data); if(a.ok) setAnalytics(await a.json()); if(selected) { const s=data.find(t=>t.trace_id===selected.trace_id); if(s) await openTrace(s); } }
    catch(e) { setError(e instanceof Error ? e.message : "Could not reach the API"); }
    finally { setLoading(false); setRefreshing(false); }
  };
  const openTrace = async (trace:Trace) => {
    try { const r=await fetch(`${API}/api/v1/traces/${encodeURIComponent(trace.trace_id)}`); if(!r.ok) throw new Error("Could not load trace details"); setSelected(await r.json()); }
    catch(e) { setError(e instanceof Error ? e.message : "Could not load trace"); }
  };
  useEffect(()=>{ void load(); const timer=window.setInterval(()=>void load(),15000); return ()=>window.clearInterval(timer); },[]);
  const filtered=useMemo(()=>traces.filter(t=>(filter==="all" || t.status===filter) && (t.name.toLowerCase().includes(query.toLowerCase()) || t.trace_id.toLowerCase().includes(query.toLowerCase()))),[traces,filter,query]);
  const totalEvents=traces.reduce((n,t)=>n+t.event_count,0);
  const failed=traces.filter(t=>t.status==="error").length;
  const success=traces.filter(t=>t.status==="success").length;
  const max= Math.max(1,...traces.map(t=>t.event_count));
  return <div className="app-shell">
    <aside className="sidebar">
      <div className="brand"><div className="brand-mark"><Box size={21}/></div><div><strong>BLACK BOX</strong><span>AGENT OBSERVABILITY</span></div></div>
      <div className="workspace-label">WORKSPACE</div><button className="workspace"><span className="workspace-dot"/>Local environment<ChevronDown size={14}/></button>
      <div className="nav-label">MONITOR</div><button className="nav-item active"><Activity size={17}/>Overview<span className="nav-live">LIVE</span></button><button className="nav-item" onClick={()=>setFilter("error")}><AlertCircle size={17}/>Failures</button><button className="nav-item" onClick={()=>setFilter("all")}><Layers3 size={17}/>All traces</button>
      <div className="sidebar-bottom"><div className="connection"><span className="pulse"/>API CONNECTION <b>LOCAL</b></div><div className="side-foot"><ShieldCheck size={15}/> Local data · No cloud sync</div><div className="version">AGENT BLACK BOX <span>v0.1.0</span></div></div>
    </aside>
    <main className="main">
      <header className="topbar"><div className="crumb">Workspace <ChevronRight size={14}/> <b>Overview</b></div><div className="top-actions"><span className="status-chip"><span className="pulse"/> API CONNECTED</span><button className="icon-button" title="Refresh traces" onClick={()=>void load()}><RefreshCw size={16} className={refreshing?"spin":""}/></button><div className="avatar">AB</div></div></header>
      <section className="page">
        <div className="page-heading"><div><div className="eyebrow"><span className="eyebrow-line"/> FLIGHT RECORDER / OVERVIEW</div><h1>Execution overview<span>.</span></h1><p>Observe what your agents do. Find what breaks. Understand every run.</p></div><div className="updated"><span className="pulse"/> AUTO-REFRESH · 15S</div></div>
        {error && <div className="error-banner"><AlertCircle size={16}/>{error}<button onClick={()=>void load()}>Retry</button></div>}
        <div className="stats-grid">
          <Stat icon={<Activity/>} label="TOTAL TRACES" value={String(traces.length)} note="Recorded executions" trend="LIVE" />
          <Stat icon={<Zap/>} label="TOTAL EVENTS" value={String(totalEvents)} note="Observable events" trend="INGESTED" />
          <Stat icon={<Check/>} label="SUCCESSFUL RUNS" value={String(success)} note={traces.length? `${Math.round(success/traces.length*100)}% success rate`:"No runs yet"} trend="HEALTHY" />
          <Stat icon={<AlertCircle/>} label="FAILED RUNS" value={String(failed)} note="Runs needing attention" trend={failed?"INVESTIGATE":"CLEAR"} warn={!!failed}/>
        </div>
        <section className="analytics-grid">
          <div className="panel chart-panel">
            <div className="panel-head"><div><div className="panel-kicker">RUN DISTRIBUTION</div><h2>Execution health</h2></div><span className="chart-caption">LAST 200 TRACES</span></div>
            <div className="health-chart">
              <div className="donut" style={{"--success": `${analytics?.success_rate ?? 0}%`, "--failed": `${analytics?.failure_rate ?? 0}%`} as React.CSSProperties}>
                <div className="donut-center"><strong>{analytics?.success_rate ?? 0}%</strong><span>SUCCESS</span></div>
              </div>
              <div className="legend">
                <div><i className="legend-success"/><span>Successful</span><b>{analytics?.successful_traces ?? 0}</b></div>
                <div><i className="legend-failed"/><span>Failed</span><b>{analytics?.failed_traces ?? 0}</b></div>
                <div><i className="legend-running"/><span>Running</span><b>{analytics?.running_traces ?? 0}</b></div>
                <small>{analytics?.total_traces ?? traces.length} recorded executions</small>
              </div>
            </div>
          </div>
          <div className="panel chart-panel">
            <div className="panel-head"><div><div className="panel-kicker">PERFORMANCE</div><h2>Tool latency</h2></div><span className="chart-caption">AVERAGE DURATION · MS</span></div>
            <div className="latency-chart">
              {(analytics?.slowest_tools ?? []).length ? (analytics?.slowest_tools ?? []).slice(0,5).map(tool => {
                const peak=Math.max(1,...(analytics?.slowest_tools ?? []).map(t=>t.avg_duration_ms));
                return <div className="latency-row" key={tool.name}><div className="latency-label"><span>{tool.name}</span><b>{tool.avg_duration_ms.toFixed(1)} ms</b></div><div className="latency-track"><i style={{width:`${Math.max(3,tool.avg_duration_ms/peak*100)}%`}}/></div><small>{tool.calls} calls · max {tool.max_duration_ms.toFixed(1)} ms</small></div>;
              }) : <div className="chart-empty">Tool timing data will appear when traces include timed tool calls.</div>}
            </div>
          </div>
        </section>
        <div className="content-grid">
          <section className="panel traces-panel"><div className="panel-head"><div><div className="panel-kicker">RECENT ACTIVITY</div><h2>Trace explorer</h2></div><div className="panel-count">{filtered.length} RUNS <span>·</span> LAST 200</div></div>
            <div className="toolbar"><div className="search"><Search size={16}/><input value={query} onChange={e=>setQuery(e.target.value)} placeholder="Search traces or IDs…"/><kbd>⌘ K</kbd></div><div className="filter-wrap"><Filter size={14}/><select value={filter} onChange={e=>setFilter(e.target.value)}><option value="all">All statuses</option><option value="success">Success</option><option value="error">Failed</option><option value="running">Running</option></select></div></div>
            <div className="table-wrap"><table><thead><tr><th>TRACE / NAME</th><th>STATUS</th><th>EVENTS</th><th>STARTED</th><th></th></tr></thead><tbody>
              {loading ? <tr><td colSpan={5} className="empty"><LoaderCircle className="spin"/> Loading traces…</td></tr> : filtered.length===0 ? <tr><td colSpan={5} className="empty"><Database size={22}/><b>No traces found</b><span>Run the SDK example to send your first trace.</span></td></tr> : filtered.map(t=><tr key={t.trace_id} className={selected?.trace_id===t.trace_id?"selected":""} onClick={()=>void openTrace(t)}><td><div className="trace-name">{t.name}</div><div className="trace-id">{shortId(t.trace_id)}</div></td><td><Status value={t.status}/></td><td><span className="event-count">{t.event_count}</span></td><td className="muted">{time(t.started_at)}</td><td><ChevronRight size={16} className="row-arrow"/></td></tr>)}
            </tbody></table></div><div className="panel-foot"><span>SHOWING {filtered.length} OF {traces.length} TRACES</span><button onClick={()=>void load()}>REFRESH <RefreshCw size={12}/></button></div>
          </section>
          <section className="panel detail-panel"><div className="panel-head"><div><div className="panel-kicker">INSPECTION</div><h2>Trace details</h2></div><span className="detail-icon"><Command size={16}/></span></div>
            {!selected ? <div className="detail-empty"><div className="empty-orbit"><Box size={27}/></div><b>Select a trace</b><span>Choose an execution from the explorer to inspect its event timeline and payloads.</span></div> : <div className="detail-body"><div className="detail-title">{selected.name}</div><code className="detail-id">{selected.trace_id}</code><div className="detail-meta"><div><span>STATUS</span><Status value={selected.status}/></div><div><span>EVENTS</span><b>{selected.events.length}</b></div><div><span>STARTED</span><b>{time(selected.started_at)}</b></div><div><span>FINISHED</span><b>{time(selected.finished_at)}</b></div></div><div className="timeline-title">EVENT TIMELINE <span>{selected.events.length} EVENTS</span></div><div className="timeline">{selected.events.map((ev,i)=><div className="event" key={ev.event_id}><div className={`event-rail ${ev.status}`}>{ev.status==="error"?<AlertCircle size={13}/>:<Zap size={13}/>}</div><div className="event-card"><div className="event-top"><b>{ev.name}</b><span>{ev.duration_ms!=null?`${ev.duration_ms.toFixed(1)} ms`:""}</span></div><div className="event-sub">{ev.event_type} · {time(ev.timestamp)}</div>{(ev.capability_type || ev.provider || ev.model) && <div className="event-tags">{ev.capability_type && <span className="capability-tag">{ev.capability_type.replace("_"," ")}</span>}{ev.provider && <span className="event-provider">{ev.provider}</span>}{ev.model && <span className="event-provider">{ev.model}</span>}</div>}{(ev.input!==undefined || ev.output!==undefined || ev.metadata!==undefined || ev.provider || ev.model || ev.capability_type) && <details><summary>Inspect payload <ChevronDown size={12}/></summary><pre>{JSON.stringify({input:ev.input,output:ev.output,error:ev.error,capability_type:ev.capability_type,provider:ev.provider,model:ev.model,metadata:ev.metadata},null,2)}</pre></details>}</div></div>)}</div></div>}
          </section>
        </div>
        <footer className="footer"><span>AGENT BLACK BOX <b>·</b> BUILT FOR THE UNSEEN EXECUTION PATH</span><span><Server size={13}/> LOCAL API <b>·</b> SQLITE STORAGE <b>·</b> <ExternalLink size={12}/><a href="http://127.0.0.1:8000/docs" target="_blank">API DOCS</a></span></footer>
      </section>
    </main>
  </div>;
}
function Stat({icon,label,value,note,trend,warn=false}:{icon:React.ReactNode;label:string;value:string;note:string;trend:string;warn?:boolean}) { return <div className="stat-card"><div className="stat-top"><span className="stat-icon">{icon}</span><span className={warn?"stat-trend warn":"stat-trend"}>{trend}</span></div><div className="stat-label">{label}</div><div className="stat-value">{value}</div><div className="stat-note">{note}</div></div>; }
function Status({value}:{value:string}) { return <span className={`status status-${value}`}><i/>{value}</span>; }
