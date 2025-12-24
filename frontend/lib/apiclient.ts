// frontend/lib/apiClient.ts
const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

export interface UserProfile {
  age: number;
  occupation: string;
  years_experience: number;
  language_clb: number;
  target_province: string;
}

export interface ProgramResult {
  program_id?: string;
  name: string;
  province: string;
  system: string;
  level: string;
  category: string;
  description: string;
  official_url: string;
  score?: number;
}

export interface AnalyzeProfileResponse {
  profile: UserProfile;
  programs: ProgramResult[];
}

export async function analyzeProfile(profile: UserProfile) {
  const response = await fetch("http://localhost:8000/api/v1/analyze-profile", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(profile),
  });

  if (!response.ok) {
    throw new Error(`API error: ${response.statusText}`);
  }

  const data = await response.json();
  
  // Ensure programs is always an array
  return {
    programs: Array.isArray(data.programs) ? data.programs : data.programs?.objects || [],
  };
}
