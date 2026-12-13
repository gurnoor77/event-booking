import { useState, type FormEvent } from "react";
import { api } from "./api";

export default function AuthForm({ onLogin }: { onLogin: (token: string) => void }) {
  const [isNew, setIsNew] = useState(false);
  const [error, setError] = useState("");

  async function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const body = Object.fromEntries(new FormData(e.currentTarget));
    try {
      if (isNew) await api("/api/auth/register", "POST", body);
      const result = await api<{ access_token: string }>("/api/auth/login", "POST", body);
      onLogin(result.access_token);
    } catch (err) {
      setError((err as Error).message);
    }
  }

  return (
    <form onSubmit={submit} className="card mx-auto mt-16 max-w-sm space-y-4">
      <h1 className="text-2xl font-bold">{isNew ? "Create account" : "Log in"}</h1>
      <input className="input" name="email" type="email" placeholder="Email" required />
      <input className="input" name="password" type="password" placeholder="Password" required minLength={8} />
      {error && <p role="alert" className="text-red-600">{error}</p>}
      <button className="btn w-full">{isNew ? "Register" : "Log in"}</button>
      <button type="button" className="link" onClick={() => setIsNew(!isNew)}>
        {isNew ? "I already have an account" : "Create an account"}
      </button>
    </form>
  );
}
