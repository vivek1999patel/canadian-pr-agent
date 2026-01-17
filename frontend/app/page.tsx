// frontend/app/page.tsx
"use client";

import { FormEvent, useState } from "react";
import { analyzeProfile, UserProfile, ProgramResult } from "@/lib/apiclient";
import { FindPRProgram } from "@/app/ui/buttons";

export default function HomePage() {
  const [profile, setProfile] = useState<UserProfile>({
    age: 28,
    occupation: "",
    years_experience: 3,
    language_clb: 7,
    target_province: "Ontario",
  });

  const [programs, setPrograms] = useState<ProgramResult[] | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setPrograms(null);

    try {
      const res = await analyzeProfile(profile);
      setPrograms(res.programs);
    } catch (err: any) {
      setError(err.message ?? "Something went wrong");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="min-h-screen flex flex-col items-center justify-center p-4">
      <div className="w-full max-w-3xl space-y-6">
        <h1 className="text-2xl font-semibold">Canadian PR Path Advisor (POC)</h1>

        {/* User Profile Form */}
        <form onSubmit={handleSubmit} className="space-y-4 border rounded-md p-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium mb-1">Age</label>
              <input
                type="number"
                value={profile.age}
                onChange={(e) => setProfile({ ...profile, age: Number(e.target.value) })}
                className="w-full border rounded px-2 py-1"
                required
                min={18}
              />
            </div>

            <div>
              <label className="block text-sm font-medium mb-1">Occupation</label>
              <input
                type="text"
                value={profile.occupation}
                onChange={(e) => setProfile({ ...profile, occupation: e.target.value })}
                className="w-full border rounded px-2 py-1"
                placeholder="e.g. Software Engineer"
                required
              />
            </div>

            <div>
              <label className="block text-sm font-medium mb-1">Years of Experience</label>
              <input
                type="number"
                value={profile.years_experience}
                onChange={(e) =>
                  setProfile({ ...profile, years_experience: Number(e.target.value) })
                }
                className="w-full border rounded px-2 py-1"
                required
                min={0}
              />
            </div>

            <div>
              <label className="block text-sm font-medium mb-1">Language CLB</label>
              <input
                type="number"
                value={profile.language_clb}
                onChange={(e) =>
                  setProfile({ ...profile, language_clb: Number(e.target.value) })
                }
                className="w-full border rounded px-2 py-1"
                required
                min={1}
                max={10}
              />
            </div>

            <div>
              <label className="block text-sm font-medium mb-1">Target Province</label>
              <input
                type="text"
                value={profile.target_province}
                onChange={(e) =>
                  setProfile({ ...profile, target_province: e.target.value })
                }
                className="w-full border rounded px-2 py-1"
                placeholder="e.g. Ontario"
                required
              />
            </div>
          </div>

          {/* <button
            type="submit"
            disabled={loading}
            className="mt-2 inline-flex items-center px-4 py-2 rounded bg-blue-600 text-white disabled:opacity-60"
          >
            {loading ? "Analyzing..." : "Find PR Programs"}
          </button> */}
          <FindPRProgram />
        </form>

        {/* Error message */}
        {error && (
          <div className="text-red-600 text-sm">
            {error}
          </div>
        )}

        {/* Results display */}
        {programs && (
          <section className="space-y-3">
            <h2 className="text-xl font-semibold">Recommended Programs</h2>
            {programs.length === 0 && (
              <p className="text-sm text-gray-600">
                No matching programs found for this profile. Try adjusting inputs.
              </p>
            )}
            <div className="space-y-3">
              {programs.map((p, index) => (
                <div key={p.program_id || `${p.name}-${index}`} className="border rounded-md p-3">
                  <div className="flex justify-between items-center">
                    <div>
                      <h3 className="font-semibold">{p.name}</h3>
                      <p className="text-xs text-gray-600">
                        {p.category} · {p.system} · {p.level} · {p.province}
                      </p>
                    </div>
                    {typeof p.score === "number" && (
                      <span className="text-xs text-gray-500">
                        score: {p.score.toFixed(3)}
                      </span>
                    )}
                  </div>
                  <p className="text-sm mt-2">{p.description}</p>
                  <a
                    href={p.official_url}
                    target="_blank"
                    rel="noreferrer"
                    className="text-sm text-blue-600 mt-2 inline-block"
                  >
                    View official details
                  </a>
                </div>
              ))}
            </div>
          </section>
        )}
      </div>
    </main>
  );
}
