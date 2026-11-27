export type SeverityLevel = "Low" | "Medium" | "High" | "Critical";

export type UserRole = "admin" | "analyst" | "viewer";

export interface User {
  id: number;
  email: string;
  full_name: string;
  role: UserRole;
  is_active: boolean;
  created_at: string;
}

export type VideoStatus = "uploaded" | "processing" | "completed" | "failed";

export interface Video {
  id: number;
  mission_name: string;
  media_type: "video" | "image";
  original_filename: string;
  status: VideoStatus;
  latitude: number | null;
  longitude: number | null;
  depth_meters: number | null;
  total_frames: number;
  frames_processed: number;
  total_objects_detected: number;
  unique_objects_tracked: number;
  avg_confidence: number;
  avg_fps: number;
  processing_time_seconds: number;
  severity_score: number;
  severity_level: string;
  created_at: string;
  completed_at: string | null;
}

export interface Detection {
  id: number;
  track_id: number;
  class_name: string;
  frame_count: number;
  best_confidence: number;
  avg_confidence: number;
  bbox_x1: number;
  bbox_y1: number;
  bbox_x2: number;
  bbox_y2: number;
}

export interface VideoDetail extends Video {
  detections: Detection[];
}

export interface Hotspot {
  id: number;
  mission_name: string;
  latitude: number;
  longitude: number;
  depth_meters: number | null;
  debris_count: number;
  severity_weight: number;
  timestamp: string;
}

export interface AnalyticsSummary {
  total_videos: number;
  completed_videos: number;
  total_objects_detected: number;
  frames_processed: number;
  average_confidence: number;
  average_processing_time_seconds: number;
  average_severity_score: number;
  class_distribution: Record<string, number>;
  class_percentages: Record<string, number>;
}

export interface TrendPoint {
  month: string;
  videos: number;
  objects: number;
  avg_severity: number;
}
