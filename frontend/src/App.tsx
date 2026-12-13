import { useCallback, useEffect, useState, type FormEvent } from "react";
import { api, readSession, type Booking, type EventItem, type Session } from "./api";
import AuthForm from "./AuthForm";
import EventCard from "./EventCard";
import EventForm, { type EventData } from "./EventForm";

export default function App() {
  const [session, setSession] = useState<Session | null>(() => {
    const token = localStorage.getItem("token");
    return token ? readSession(token) : null;
  });

  function login(token: string) {
    localStorage.setItem("token", token);
    setSession(readSession(token));
  }

  function logout() {
    localStorage.removeItem("token");
    setSession(null);
  }

  return session ? <Dashboard isAdmin={session.isAdmin} onLogout={logout} /> : <AuthForm onLogin={login} />;
}

function Dashboard({ isAdmin, onLogout }: { isAdmin: boolean; onLogout: () => void }) {
  const [page, setPage] = useState<"events" | "bookings">("events");
  const [events, setEvents] = useState<EventItem[]>([]);
  const [bookings, setBookings] = useState<Booking[]>([]);
  const [query, setQuery] = useState("");
  const [editing, setEditing] = useState<EventItem | "new" | null>(null);
  const [message, setMessage] = useState("");

  const load = useCallback(async () => {
    try {
      if (page === "events") setEvents(await api(`/api/events/search?${query}`));
      else setBookings(await api("/api/bookings/me"));
    } catch (err) {
      const text = (err as Error).message;
      if (text === "Please log in") onLogout();
      else setMessage(text);
    }
  }, [page, query, onLogout]);

  useEffect(() => { load(); }, [load]);

  /** Runs a change, shows the outcome and reloads the list. */
  async function run(action: () => Promise<unknown>, success: string) {
    try {
      await action();
      setMessage(success);
      setEditing(null);
    } catch (err) {
      setMessage((err as Error).message);
    }
    await load();
  }

  function search(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const filled = [...new FormData(e.currentTarget)].filter(([, v]) => v !== "") as [string, string][];
    setQuery(new URLSearchParams(filled).toString());
  }

  function save(data: EventData) {
    const isNew = editing === "new";
    const path = isNew ? "/api/events" : `/api/events/${(editing as EventItem).id}`;
    run(() => api(path, isNew ? "POST" : "PUT", data), "Event saved");
  }

  return (
    <main className="mx-auto max-w-5xl space-y-5 p-4">
      <nav className="flex flex-wrap items-center gap-4">
        <h1 className="mr-auto text-2xl font-bold">Event Tickets</h1>
        <button className="link" onClick={() => { setPage("events"); setMessage(""); }}>Events</button>
        <button className="link" onClick={() => { setPage("bookings"); setMessage(""); }}>My Bookings</button>
        {isAdmin && <button className="btn" onClick={() => { setPage("events"); setEditing("new"); }}>Add event</button>}
        <button className="link" onClick={onLogout}>Log out</button>
      </nav>
      {message && <p role="status" className="card">{message}</p>}

      {page === "events" ? (
        <>
          {editing && (
            <EventForm key={editing === "new" ? "new" : editing.id} event={editing === "new" ? undefined : editing} onSave={save} onCancel={() => setEditing(null)} />
          )}
          <form onSubmit={search} className="card grid gap-3 sm:grid-cols-4">
            <input className="input" name="name" placeholder="Name" />
            <input className="input" name="venue" placeholder="Venue" />
            <select className="input" name="category">
              <option value="">All categories</option>
              {["concert", "conference", "sports", "theatre"].map((c) => <option key={c}>{c}</option>)}
            </select>
            <input className="input" name="min_price" type="number" min="0" placeholder="Min price" />
            <input className="input" name="max_price" type="number" min="0" placeholder="Max price" />
            <label>From <input className="input" name="date_from" type="date" /></label>
            <label>To <input className="input" name="date_to" type="date" /></label>
            <button className="btn self-end">Search</button>
          </form>
          {events.length === 0 && <p>No upcoming events found.</p>}
          <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {events.map((event) => (
              <EventCard
                key={event.id}
                event={event}
                isAdmin={isAdmin}
                onBook={(tickets) => run(() => api(`/api/events/${event.id}/book`, "POST", { tickets }), "Booking confirmed")}
                onEdit={() => setEditing(event)}
                onDelete={() => confirm(`Delete ${event.name}?`) && run(() => api(`/api/events/${event.id}`, "DELETE"), "Event deleted")}
                onAddSeats={(seats) => run(() => api(`/api/events/${event.id}/add-seats`, "POST", { seats }), "Seats added")}
              />
            ))}
          </section>
        </>
      ) : (
        <section className="space-y-3">
          {bookings.length === 0 && <p>You have no bookings yet.</p>}
          {bookings.map((b) => (
            <article key={b.id} className="card flex flex-wrap items-center justify-between gap-3">
              <div>
                <h2 className="font-bold">{b.event.name}</h2>
                <p>{b.tickets} ticket(s) · ₹{b.total_price} · {b.status}</p>
                <p className="text-slate-500">{new Date(b.event.starts_at).toLocaleString()}</p>
              </div>
              {b.status === "confirmed" && new Date(b.event.starts_at) > new Date() && (
                <button className="btn" onClick={() => run(() => api(`/api/bookings/${b.id}/cancel`, "POST"), "Booking cancelled")}>Cancel</button>
              )}
            </article>
          ))}
        </section>
      )}
    </main>
  );
}
