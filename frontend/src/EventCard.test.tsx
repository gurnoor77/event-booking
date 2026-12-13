// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import EventCard from "./EventCard";

afterEach(cleanup);

const event = {
  id: 1, code: "ROCK-1", name: "Rock Night", venue: "City Hall",
  category: "concert", starts_at: "2099-01-01T10:00:00Z", price: 500, seats: 10,
};

function show(changes = {}, isAdmin = false) {
  const onBook = vi.fn();
  render(
    <EventCard event={{ ...event, ...changes }} isAdmin={isAdmin} onBook={onBook}
      onEdit={vi.fn()} onDelete={vi.fn()} onAddSeats={vi.fn()} />,
  );
  const button = screen.getByRole("button", { name: "Book" }) as HTMLButtonElement;
  return { onBook, button };
}

describe("EventCard", () => {
  it("books the chosen number of tickets", () => {
    const { onBook, button } = show();
    fireEvent.change(screen.getByLabelText("Tickets"), { target: { value: "3" } });
    fireEvent.click(button);
    expect(onBook).toHaveBeenCalledWith(3);
  });

  it("disables booking when sold out", () => {
    expect(show({ seats: 0 }).button.disabled).toBe(true);
  });

  it("disables booking once the event has started", () => {
    expect(show({ starts_at: "2020-01-01T10:00:00Z" }).button.disabled).toBe(true);
  });

  it("hides admin actions from normal users", () => {
    show();
    expect(screen.queryByRole("button", { name: "Delete" })).toBeNull();
  });
});
