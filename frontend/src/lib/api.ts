import axios from "axios";

// Match exact shapes from API_SPECIFICATION.md and backend Pydantic models
export interface LocationOut {
  lat: number;
  lng: number;
}

export interface AnomalyFlagOut {
  flag_type: string;
  severity: "info" | "warning" | "critical";
  reason: string;
  score: number | null;
}

export interface AIAssessmentOut {
  crop_detected: string;
  damage_type: string;
  damage_percentage: number;
  quality_score: number;
  blur_score: number;
  weather_correlation: number;
  anomaly_flags: AnomalyFlagOut[];
}

export interface LossReportOut {
  id: string;
  farmer_name: string;
  farmer_phone: string;
  village: string;
  district: string;
  state: string;
  crop_type: string;
  incident_type: string;
  incident_time: string;
  status: string;
  priority: string;
  confidence_score: number;
  location: LocationOut;
  evidence_image_url: string | null;
  ai_assessment: AIAssessmentOut | null;
}

export interface WeatherSummary {
  rainfall_mm: number | null;
  max_temperature: number | null;
  wind_speed_kmh: number | null;
  anomaly_score: number | null;
  event_type: string | null;
  correlation_narrative: string;
}

export interface GeoCluster {
  cluster_id: string;
  district: string;
  village: string;
  lat: number;
  lng: number;
  report_count: number;
  dominant_incident_type: string;
  avg_confidence_score: number;
  weather: WeatherSummary;
}

export interface StandardResponse<T> {
  status: "success" | "error";
  message?: string;
  data: T;
}

// Create an Axios instance
export const api = axios.create({
  baseURL: "http://localhost:8000/api",
});

// Interceptor to attach JWT token
api.interceptors.request.use((config) => {
  if (typeof window !== "undefined") {
    const token = localStorage.getItem("access_token");
    const url = config.url ?? "(unknown)";
    if (token) {
      config.headers.set("Authorization", `Bearer ${token}`);
      console.log(`[DIAG] ${config.method?.toUpperCase()} ${url} — Authorization: Bearer ${token.substring(0, 20)}...`);
    } else {
      console.warn(`[DIAG] ${config.method?.toUpperCase()} ${url} — NO TOKEN in localStorage`);
    }
  }
  return config;
});

// Interceptor to log responses/errors
api.interceptors.response.use(
  (response) => {
    console.log(`[DIAG] Response ${response.status} from ${response.config.url}`);
    return response;
  },
  (error) => {
    const url = error.config?.url ?? "(unknown)";
    const status = error.response?.status ?? "NETWORK_ERROR";
    const detail = error.response?.data?.detail ?? error.message;
    console.error(`[DIAG] ERROR ${status} from ${url} — ${JSON.stringify(detail)}`);
    return Promise.reject(error);
  }
);

export const apiService = {
  // Official Dashboard
  getReports: async () => {
    const res = await api.get<StandardResponse<LossReportOut[]>>("/reports");
    return res.data.data;
  },

  getGeoSummary: async () => {
    const res = await api.get<StandardResponse<GeoCluster[]>>("/reports/geo-summary");
    return res.data.data;
  },

  updateReportStatus: async (reportId: string, status: string, remarks?: string) => {
    const formData = new FormData();
    formData.append("status", status);
    if (remarks) formData.append("remarks", remarks);
    
    const res = await api.patch<StandardResponse<any>>(`/reports/${reportId}/status`, formData);
    return res.data.data;
  },

  // Farmer Portal
  getMyReports: async () => {
    const res = await api.get<StandardResponse<LossReportOut[]>>("/reports/me");
    return res.data.data;
  },

  submitReport: async (data: FormData) => {
    const res = await api.post<StandardResponse<{ id: string; confidence_score: number }>>(
      "/reports/submit",
      data,
      { headers: { "Content-Type": "multipart/form-data" } }
    );
    return res.data.data;
  },

  // Auth
  login: async (phone: string, role: string = "official", password: string = "password123") => {
    const res = await api.post<StandardResponse<{ access_token: string, role: string }>>("/auth/login", {
      phone,
      password,
    });
    
    const { access_token } = res.data.data;
    if (typeof window !== "undefined") {
      localStorage.setItem("access_token", access_token);
    }
    
    return res.data.data;
  }
};
