import type { FormEvent } from "react";
import type { EventItem } from "./api";

export type EventData = Omit<EventItem, "id">;

type Props = { event?: EventItem; onSave: (data: EventData) => void; onCancel: () => void };

/** Turns a UTC time from the server into the value a datetime-local input expects. */
function toLocalInput(iso: string) {
  const date = new Date(iso);
  return new Date(date.getTime() - date.getTimezoneOffset() * 60_000).toISOString().slice(0, 16);
}

export default function EventForm({ event, onSave, onCancel }: Props) {
  function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const f = Object.fromEntries(new FormData(e.currentTarget)) as Record<string, string>;
    onSave({
      code: f.code, name: f.name, venue: f.venue, category: f.category,
      starts_at: new Date(f.starts_at).toISOString(),
      price: Number(f.price), seats: Number(f.seats),
    });
  }

  return (
    <form onSubmit={submit} className="card grid gap-3 sm:grid-cols-2">
      <h2 className="text-lg font-semibold sm:col-span-2">{event ? "Edit event" : "New event"}</h2>
      <input className="input" name="code" placeholder="Event code" defaultValue={event?.code} required />
      <input className="input" name="name" placeholder="Name" defaultValue={event?.name} required />
      <input className="input" name="venue" placeholder="Venue" defaultValue={event?.venue} required />
      <select className="input" name="category" defaultValue={event?.category}>
        {["concert", "conference", "sports", "theatre"].map((c) => <option key={c}>{c}</option>)}
      </select>
      <input className="input" name="starts_at" type="datetime-local" defaultValue={event && toLocalInput(event.starts_at)} required />
      <input className="input" name="price" type="number" min="0" placeholder="Price (₹)" defaultValue={event?.price} required />
      <input className="input" name="seats" type="number" min="0" placeholder="Seats" defaultValue={event?.seats} required />
      <div className="flex gap-3">
        <button className="btn">Save</button>
        <button type="button" className="link" onClick={onCancel}>Close</button>
      </div>
    </form>
  );
}
