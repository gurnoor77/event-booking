const BASE = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

export type EventItem = {
  id: number; code: string; name: string; venue: string; category: string;
  starts_at: string; price: number; seats: number;
};

export type Booking = {
  id: number; tickets: number; total_price: number; status: string; event: EventItem;
};

export type Session = { token: string; isAdmin: boolean };

export async function api<T>(path: string, method = "GET", body?: unknown): Promise<T> {
  const token = localStorage.getItem("token");
  const response = await fetch(BASE + path, {
    method,
    headers: {
      "Content-Type": "application/json",
      ...(token && { Authorization: `Bearer ${token}` }),
    },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  if (response.status === 204) return undefined as T;
  const data = await response.json();
  if (!response.ok) {
    const detail = data.detail;
    throw new Error(
      typeof detail === "string"
        ? detail
        : detail.map((d: { loc: string[]; msg: string }) => `${d.loc.at(-1)}: ${d.msg}`).join(", "),
    );
  }
  return data as T;
}

/** The server checks every request; this only decides which buttons to show. */
export function readSession(token: string): Session {
  const payload = token.split(".")[1].replace(/-/g, "+").replace(/_/g, "/");
  return { token, isAdmin: JSON.parse(atob(payload)).role === "admin" };
}
