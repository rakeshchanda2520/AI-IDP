"use client";

import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { LockKeyhole } from "lucide-react";
import { api } from "@/lib/api";
import { setToken } from "@/lib/auth";

export default function LoginPage() {
  const router = useRouter();
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [fullName, setFullName] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setLoading(true);
    setError(null);
    try {
      if (mode === "register") {
        await api.register({ email, full_name: fullName, password });
      }
      const token = await api.login({ email, password });
      setToken(token.access_token);
      router.push("/");
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Authentication failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="grid min-h-screen place-items-center bg-panel px-4">
      <form className="w-full max-w-md rounded border border-line bg-white p-6 shadow-sm" onSubmit={submit}>
        <div className="mb-6 flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded bg-brand text-white">
            <LockKeyhole size={20} aria-hidden />
          </div>
          <div>
            <h1 className="text-xl font-semibold">AI IDP Console</h1>
            <p className="text-sm text-slate-500">Sign in to process and review documents.</p>
          </div>
        </div>

        <div className="mb-5 grid grid-cols-2 rounded border border-line p-1 text-sm">
          <button
            className={`rounded px-3 py-2 ${mode === "login" ? "bg-ink text-white" : "text-slate-600"}`}
            onClick={() => setMode("login")}
            type="button"
          >
            Login
          </button>
          <button
            className={`rounded px-3 py-2 ${mode === "register" ? "bg-ink text-white" : "text-slate-600"}`}
            onClick={() => setMode("register")}
            type="button"
          >
            Register
          </button>
        </div>

        {mode === "register" ? (
          <label className="mb-4 block text-sm">
            <span className="mb-1 block font-medium">Full name</span>
            <input
              className="focus-ring w-full rounded border border-line px-3 py-2"
              onChange={(event) => setFullName(event.target.value)}
              required
              value={fullName}
            />
          </label>
        ) : null}

        <label className="mb-4 block text-sm">
          <span className="mb-1 block font-medium">Email</span>
          <input
            className="focus-ring w-full rounded border border-line px-3 py-2"
            onChange={(event) => setEmail(event.target.value)}
            required
            type="email"
            value={email}
          />
        </label>

        <label className="mb-4 block text-sm">
          <span className="mb-1 block font-medium">Password</span>
          <input
            className="focus-ring w-full rounded border border-line px-3 py-2"
            minLength={10}
            onChange={(event) => setPassword(event.target.value)}
            required
            type="password"
            value={password}
          />
        </label>

        {error ? <p className="mb-4 rounded bg-red-50 px-3 py-2 text-sm text-red-700">{error}</p> : null}

        <button
          className="focus-ring flex w-full items-center justify-center rounded bg-brand px-4 py-2 text-sm font-medium text-white disabled:opacity-60"
          disabled={loading}
          type="submit"
        >
          {loading ? "Please wait" : mode === "login" ? "Sign in" : "Create account"}
        </button>
      </form>
    </main>
  );
}

