import { useState } from "react";
import type { EventItem } from "./api";

type Props = {
  event: EventItem;
  isAdmin: boolean;
  onBook: (tickets: number) => void;
  onEdit: () => void;
  onDelete: () => void;
  onAddSeats: (seats: number) => void;
};

export default function EventCard({ event, isAdmin, onBook, onEdit, onDelete, onAddSeats }: Props) {
  const [tickets, setTickets] = useState(1);
  const [extra, setExtra] = useState(10);
  const soldOut = event.seats === 0;
  const started = new Date(event.starts_at) <= new Date();

  return (
    <article className="card space-y-2">
      <p className="text-xs font-semibold uppercase text-indigo-600">{event.category} · {event.code}</p>
      <h2 className="text-xl font-bold">{event.name}</h2>
      <p>{event.venue}</p>
      <p className="text-slate-500">{new Date(event.starts_at).toLocaleString()}</p>
      <p>₹{event.price} · {soldOut ? "Sold out" : `${event.seats} seats left`}</p>
      <div className="flex gap-2">
        <input aria-label="Tickets" className="input w-20!" type="number" min="1" max={event.seats} value={tickets} onChange={(e) => setTickets(Number(e.target.value))} />
        <button className="btn" disabled={soldOut || started} onClick={() => onBook(tickets)}>Book</button>
      </div>
      {isAdmin && (
        <div className="flex flex-wrap items-center gap-3 border-t border-slate-200 pt-3">
          <button className="link" onClick={onEdit}>Edit</button>
          <button className="link" onClick={onDelete}>Delete</button>
          <input aria-label="Seats to add" className="input w-20!" type="number" min="1" value={extra} onChange={(e) => setExtra(Number(e.target.value))} />
          <button className="link" onClick={() => onAddSeats(extra)}>Add seats</button>
        </div>
      )}
    </article>
  );
}
