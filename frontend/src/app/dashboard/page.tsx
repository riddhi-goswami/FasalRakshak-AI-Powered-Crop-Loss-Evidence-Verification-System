"use client";

import { useState, useEffect, useRef } from "react";
import { Search, Map as MapIcon, List, CheckCircle2, XCircle, AlertTriangle, CloudRain, Fingerprint, Activity, Clock, Loader2, MapPin } from "lucide-react";
import Link from "next/link";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api, apiService, LossReportOut } from "@/lib/api";
import * as maplibregl from "maplibre-gl";
import "maplibre-gl/dist/maplibre-gl.css";

export default function OfficialDashboard() {
  const [activeTab, setActiveTab] = useState<"map" | "list">("list");
  const [selectedReportId, setSelectedReportId] = useState<string | null>(null);
  const [remarks, setRemarks] = useState("");
  const [authReady, setAuthReady] = useState(false);
  const [authError, setAuthError] = useState<string | null>(null);
  const queryClient = useQueryClient();

  // Ensure an official-role token is in localStorage before firing any query
  useEffect(() => {
    const OFFICIAL_PHONE = "demo_official_001";
    const OFFICIAL_PASS  = "official123";

    const ensureOfficialAuth = async () => {
      try {
        // Check if current token already has official/admin role
        const existing = localStorage.getItem("access_token");
        if (existing) {
          const payload = JSON.parse(atob(existing.split(".")[1]));
          if (payload.role === "official" || payload.role === "admin") {
            console.log("[DIAG] Dashboard — existing token is official role, skipping re-login");
            setAuthReady(true);
            return;
          }
          console.warn("[DIAG] Dashboard — existing token role:", payload.role, "— logging in as official");
        }
        // Login as fixed official demo account
        try {
          const res = await apiService.login(OFFICIAL_PHONE, "official", OFFICIAL_PASS);
          console.log("[DIAG] Dashboard official login SUCCESS — role:", res.role);
        } catch {
          // Login failed — attempt registration (handles both "user not found" and "wrong password" cases)
          console.log("[DIAG] Dashboard — attempting registration of official demo user");
          try {
            await api.post("/auth/register", {
              name: "Demo Official",
              phone: OFFICIAL_PHONE,
              password: OFFICIAL_PASS,
              role: "official",
              language: "en",
            });
          } catch (regErr: any) {
            if (regErr?.response?.status !== 409) {
              console.error("[DIAG] Registration error:", regErr?.response?.status);
            } else {
              console.log("[DIAG] Official user already exists (409), proceeding to login...");
            }
          }
          // Always attempt login after register (whether 201 or 409)
          const res2 = await apiService.login(OFFICIAL_PHONE, "official", OFFICIAL_PASS);
          console.log("[DIAG] Dashboard post-register login SUCCESS — role:", res2.role);
        }
      } catch (e) {
        console.error("[DIAG] Dashboard auth failed:", e);
        setAuthError("Could not authenticate as official. Backend may be unreachable.");
      } finally {
        setAuthReady(true);
      }
    };
    // Defer to next tick — avoids "Router action dispatched before initialization" in Next.js 16
    const timer = setTimeout(ensureOfficialAuth, 0);
    return () => clearTimeout(timer);
  }, []);

  // Fetch Reports — only after official token is confirmed
  const { data: reports, isLoading, isError, error } = useQuery({
    queryKey: ["reports"],
    queryFn: () => apiService.getReports(),
    retry: false,
    enabled: authReady,
  });

  // Update Status Mutation
  const mutation = useMutation({
    mutationFn: ({ id, status, rmk }: { id: string, status: string, rmk: string }) => 
      apiService.updateReportStatus(id, status, rmk),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["reports"] });
      setRemarks("");
    }
  });

  const selectedReport = reports?.find(r => r.id === selectedReportId) || null;

  const handleStatusUpdate = (status: string) => {
    if (!selectedReportId) return;
    mutation.mutate({ id: selectedReportId, status, rmk: remarks });
  };

  const getStatusColor = (status: string) => {
    if (status === "verified") return "text-emerald-500 bg-emerald-500/10 border-emerald-500/20";
    if (status === "rejected") return "text-red-500 bg-red-500/10 border-red-500/20";
    return "text-blue-400 bg-blue-500/10 border-blue-500/20";
  };

  return (
    <div className="flex h-screen bg-background text-foreground overflow-hidden">
      {/* LEFT SIDEBAR: Inbox */}
      <aside className="w-96 border-r border-border bg-card flex flex-col z-10 shadow-2xl relative">
        <div className="p-6 border-b border-border">
          <Link href="/" className="font-display font-bold text-xl text-white mb-6 block">
            Fasal<span className="text-primary">Rakshak</span> HQ
          </Link>
          <div className="relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-zinc-500" size={18} />
            <input 
              type="text" 
              placeholder="Search reports or farmers..." 
              className="w-full bg-input border border-border rounded-lg pl-10 pr-4 py-2.5 text-sm text-white focus:ring-2 focus:ring-primary outline-none"
            />
          </div>
          <div className="flex gap-2 mt-4 p-1 bg-zinc-900 rounded-lg">
            <button 
              onClick={() => { console.log("[DIAG] Inbox tab clicked — activeTab before:", activeTab); setActiveTab("list"); }}
              className={`flex-1 flex items-center justify-center gap-2 py-1.5 text-sm font-medium rounded-md transition-colors ${activeTab === "list" ? "bg-zinc-800 text-white" : "text-zinc-400 hover:text-white"}`}
            >
              <List size={16} /> Inbox
            </button>
            <button 
              onClick={() => { console.log("[DIAG] GIS Map tab clicked — activeTab before:", activeTab); setActiveTab("map"); }}
              className={`flex-1 flex items-center justify-center gap-2 py-1.5 text-sm font-medium rounded-md transition-colors ${activeTab === "map" ? "bg-zinc-800 text-white" : "text-zinc-400 hover:text-white"}`}
            >
              <MapIcon size={16} /> GIS Map
            </button>
          </div>
        </div>

        <div className="flex-1 overflow-y-auto p-4 space-y-3">
          {authError ? (
            <div className="p-4 text-center">
              <AlertTriangle className="text-red-500 mx-auto mb-2" size={24} />
              <p className="text-red-400 text-sm">{authError}</p>
            </div>
          ) : isLoading || !authReady ? (
            <div className="flex justify-center p-8 text-zinc-500"><Loader2 className="animate-spin" /></div>
          ) : isError ? (
            <div className="p-4 text-center">
              <AlertTriangle className="text-red-500 mx-auto mb-2" size={24} />
              <p className="text-red-400 text-sm">{(error as any)?.message || "Failed to load reports."}</p>
            </div>
          ) : reports?.map((report) => (
            <div 
              key={report.id}
              onClick={() => setSelectedReportId(report.id)}
              className={`p-4 rounded-xl cursor-pointer transition-all border ${selectedReportId === report.id ? "bg-primary/10 border-primary/50" : "bg-zinc-900/50 border-transparent hover:bg-zinc-900"}`}
            >
              <div className="flex justify-between items-start mb-2">
                <h3 className="font-semibold text-white">{report.farmer_name}</h3>
                <span className="text-xs text-zinc-500 flex items-center gap-1">
                  <Clock size={12}/> {new Date(report.incident_time).toLocaleDateString()}
                </span>
              </div>
              <div className="flex items-center gap-2 text-sm mb-3">
                <span className="px-2 py-0.5 rounded bg-zinc-800 text-zinc-300">{report.crop_type}</span>
                <span className={`px-2 py-0.5 rounded border text-xs capitalize ${getStatusColor(report.status)}`}>
                  {report.status.replace("_", " ")}
                </span>
              </div>
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <Activity size={14} className={report.confidence_score >= 80 ? "text-emerald-500" : "text-warning"} />
                  <span className={`text-sm font-bold ${report.confidence_score >= 80 ? "text-emerald-500" : "text-warning"}`}>
                    {report.confidence_score}% Confidence
                  </span>
                </div>
              </div>
            </div>
          ))}
          {reports?.length === 0 && <p className="text-center text-zinc-500 py-8">No reports found.</p>}
        </div>
      </aside>

      {/* MAIN CONTENT AREA */}
      <main className="flex-1 relative flex bg-zinc-950">
        
        {activeTab === "map" && (
          <MapComponent reports={reports || []} onSelectReport={setSelectedReportId} />
        )}

        {/* EVIDENCE INTELLIGENCE DRAWER */}
        {selectedReport && (
          <div className="w-full max-w-4xl mx-auto p-8 z-10 flex flex-col gap-6 overflow-y-auto backdrop-blur-sm bg-background/80 m-4 rounded-2xl border border-border shadow-2xl">
            <header className="flex items-start justify-between">
              <div>
                <h2 className="text-3xl font-display font-bold text-white mb-2">Claim ID: <span className="text-zinc-500 font-mono text-xl">{selectedReport.id.split('-')[0]}</span></h2>
                <p className="text-zinc-400 flex items-center gap-2 text-sm">
                  <MapPin size={14} /> {selectedReport.village}, {selectedReport.district} 
                  <span className="text-zinc-600 font-mono">({selectedReport.location.lat.toFixed(4)}, {selectedReport.location.lng.toFixed(4)})</span>
                </p>
                <p className="text-zinc-400 text-sm mt-1">Incident: {selectedReport.incident_type}</p>
              </div>
              <div className="flex flex-col items-end gap-2">
                <div className="flex gap-2">
                  <button 
                    onClick={() => handleStatusUpdate("verified")}
                    disabled={mutation.isPending}
                    className="flex items-center gap-2 px-5 py-2 rounded-xl font-semibold bg-emerald-500/10 text-emerald-500 hover:bg-emerald-500/20 transition-colors border border-emerald-500/20 disabled:opacity-50"
                  >
                    <CheckCircle2 size={16} /> Approve
                  </button>
                  <button 
                    onClick={() => handleStatusUpdate("rejected")}
                    disabled={mutation.isPending}
                    className="flex items-center gap-2 px-5 py-2 rounded-xl font-semibold bg-red-500/10 text-red-500 hover:bg-red-500/20 transition-colors border border-red-500/20 disabled:opacity-50"
                  >
                    <XCircle size={16} /> Reject
                  </button>
                </div>
                <input 
                  type="text" 
                  value={remarks}
                  onChange={(e) => setRemarks(e.target.value)}
                  placeholder="Audit remarks (optional)" 
                  className="bg-input border border-border text-xs text-white rounded px-3 py-1.5 w-full outline-none focus:border-primary"
                />
              </div>
            </header>

            <div className="grid grid-cols-3 gap-6">
              {/* Evidence Photo */}
              <div className="col-span-2 bg-card rounded-2xl p-2 aspect-[4/3] relative overflow-hidden flex items-center justify-center border border-border">
                {selectedReport.evidence_image_url ? (
                  // eslint-disable-next-line @next/next/no-img-element
                  <img src={selectedReport.evidence_image_url} alt="Crop Evidence" className="w-full h-full object-cover rounded-xl" />
                ) : (
                  <p className="text-zinc-500 text-sm">Image unavailable (Pending MinIO sync)</p>
                )}
              </div>

              {/* AI Score Breakdown */}
              <div className="col-span-1 flex flex-col gap-4">
                <div className="bg-card p-6 rounded-2xl border-t-4 border-t-primary shadow-xl">
                  <h3 className="text-zinc-400 text-sm font-medium mb-1">Composite AI Confidence</h3>
                  <div className="text-5xl font-display font-bold text-white mb-4">
                    {selectedReport.confidence_score}<span className="text-xl text-zinc-500">%</span>
                  </div>
                  
                  {selectedReport.ai_assessment ? (
                    <div className="space-y-4">
                      <div>
                        <div className="flex justify-between text-xs mb-1">
                          <span className="text-zinc-400 text-ellipsis overflow-hidden whitespace-nowrap max-w-[120px]">{selectedReport.ai_assessment.damage_type} (CV)</span>
                          <span className="text-emerald-400">{selectedReport.ai_assessment.damage_percentage}%</span>
                        </div>
                        <div className="h-1.5 w-full bg-zinc-800 rounded-full overflow-hidden">
                          <div className="h-full bg-emerald-400 transition-all duration-1000" style={{ width: `${selectedReport.ai_assessment.damage_percentage}%` }} />
                        </div>
                      </div>
                      <div>
                        <div className="flex justify-between text-xs mb-1">
                          <span className="text-zinc-400 flex items-center gap-1"><CloudRain size={12}/> Weather Match</span>
                          <span className="text-emerald-400">{selectedReport.ai_assessment.weather_correlation}%</span>
                        </div>
                        <div className="h-1.5 w-full bg-zinc-800 rounded-full overflow-hidden">
                          <div className="h-full bg-emerald-400 transition-all duration-1000" style={{ width: `${selectedReport.ai_assessment.weather_correlation}%` }} />
                        </div>
                      </div>
                      <div>
                        <div className="flex justify-between text-xs mb-1">
                          <span className="text-zinc-400 flex items-center gap-1"><Fingerprint size={12}/> Quality (Blur)</span>
                          <span className="text-emerald-400">{selectedReport.ai_assessment.quality_score}%</span>
                        </div>
                        <div className="h-1.5 w-full bg-zinc-800 rounded-full overflow-hidden">
                          <div className="h-full bg-emerald-400 transition-all duration-1000" style={{ width: `${selectedReport.ai_assessment.quality_score}%` }} />
                        </div>
                      </div>
                    </div>
                  ) : (
                    <p className="text-xs text-zinc-500 animate-pulse flex items-center gap-2"><Loader2 size={12} className="animate-spin" /> AI Processing pending...</p>
                  )}
                </div>

                <div className="bg-card p-6 rounded-2xl flex-1 shadow-xl overflow-y-auto">
                  <h3 className="text-zinc-400 text-sm font-medium mb-4">Integrity Flags</h3>
                  
                  {selectedReport.ai_assessment?.anomaly_flags.length === 0 ? (
                    <div className="flex items-start gap-3 p-3 rounded-lg bg-emerald-500/10 border border-emerald-500/20 text-emerald-400">
                      <CheckCircle2 size={18} className="shrink-0 mt-0.5" />
                      <p className="text-xs leading-relaxed">No anomalies detected. Image and metadata are clean.</p>
                    </div>
                  ) : (
                    selectedReport.ai_assessment?.anomaly_flags.map((flag, i) => (
                      <div key={i} className={`flex items-start gap-3 p-3 rounded-lg border mb-3 ${
                        flag.severity === 'critical' ? 'bg-red-500/10 border-red-500/20 text-red-500' :
                        'bg-warning/10 border-warning/20 text-warning'
                      }`}>
                        <AlertTriangle size={18} className="shrink-0 mt-0.5" />
                        <div>
                          <p className="text-xs font-bold uppercase tracking-wider mb-1">{flag.flag_type}</p>
                          <p className="text-xs leading-relaxed opacity-90">{flag.reason}</p>
                        </div>
                      </div>
                    ))
                  )}
                </div>
              </div>
            </div>
          </div>
        )}
        
        {!selectedReport && activeTab === "list" && (
          <div className="absolute inset-0 z-10 flex flex-col items-center justify-center text-zinc-500 bg-background/50 backdrop-blur-sm">
            <List size={48} className="mb-4 opacity-20" />
            <p>Select a report from the inbox to begin verification</p>
          </div>
        )}
      </main>
    </div>
  );
}

function MapComponent({ reports, onSelectReport }: { reports: LossReportOut[], onSelectReport: (id: string) => void }) {
  const mapContainer = useRef<HTMLDivElement>(null);
  const map = useRef<maplibregl.Map | null>(null);
  const markers = useRef<{ [key: string]: maplibregl.Marker }>({});

  useEffect(() => {
    if (map.current || !mapContainer.current) return;
    
    map.current = new maplibregl.Map({
      container: mapContainer.current,
      style: {
        version: 8,
        sources: {
          osm: {
            type: 'raster',
            tiles: ['https://a.tile.openstreetmap.org/{z}/{x}/{y}.png'],
            tileSize: 256,
            attribution: '&copy; OpenStreetMap Contributors',
          }
        },
        layers: [
          {
            id: 'osm',
            type: 'raster',
            source: 'osm',
            minzoom: 0,
            maxzoom: 19
          }
        ]
      },
      center: [76.9905, 29.6857], // Karnal, India
      zoom: 6
    });
  }, []);

  useEffect(() => {
    if (!map.current || !reports) return;
    
    // Clear old markers
    Object.values(markers.current).forEach(m => m.remove());
    markers.current = {};

    reports.forEach(r => {
      const el = document.createElement('div');
      el.className = 'w-4 h-4 rounded-full bg-primary border-2 border-white shadow cursor-pointer relative group';
      
      const tooltip = document.createElement('div');
      tooltip.className = 'absolute bottom-full left-1/2 -translate-x-1/2 mb-2 px-2 py-1 bg-black text-white text-xs rounded opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap pointer-events-none';
      tooltip.innerText = `${r.farmer_name} - ${r.crop_type}`;
      el.appendChild(tooltip);

      el.onclick = () => onSelectReport(r.id);

      const m = new maplibregl.Marker(el)
        .setLngLat([r.location.lng, r.location.lat])
        .addTo(map.current!);
      
      markers.current[r.id] = m;
    });
  }, [reports, onSelectReport]);

  return <div ref={mapContainer} className="absolute inset-0 z-0" />;
}
