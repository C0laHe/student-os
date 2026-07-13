import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";

import App from "./App";

function jsonResponse(body: unknown): Response {
  return new Response(JSON.stringify(body), {
    status: 200,
    headers: { "Content-Type": "application/json" },
  });
}

function loginResponse(): Response {
  return jsonResponse({
    authorization_url: null,
    configured: false,
    message: "Google OAuth is not configured yet. Use mock sync for local development.",
  });
}

function itemsResponse(): Response {
  return jsonResponse([
    {
      id: 1,
      item_type: "deadline",
      title: "Submit CS201 Assignment 3",
      summary: "Assignment 3 is available and must be submitted by the Friday deadline.",
      course: "CS201",
      due_at: "2026-07-17T23:59:00",
      action_required: "Submit Assignment 3 on the course page.",
      confidence: 0.96,
      status: "new",
      source_email: {
        id: 1,
        gmail_message_id: "mock-cs201-assignment-3",
        sender: "Prof. Rivera <rivera@university.edu>",
        subject: "CS201 Assignment 3 due Friday",
        received_at: "2026-07-10T09:30:00",
        snippet: "Assignment 3 has been posted.",
      },
    },
  ]);
}

function sourceResponse(): Response {
  return jsonResponse({
    id: 1,
    gmail_message_id: "mock-cs201-assignment-3",
    sender: "Prof. Rivera <rivera@university.edu>",
    subject: "CS201 Assignment 3 due Friday",
    received_at: "2026-07-10T09:30:00",
    snippet: "Assignment 3 has been posted.",
    body_text: "Please submit your solution by Friday, July 17, 2026 at 11:59 PM.",
  });
}

afterEach(() => {
  vi.restoreAllMocks();
});

describe("App", () => {
  it("renders the empty dashboard state", async () => {
    vi.spyOn(globalThis, "fetch")
      .mockResolvedValueOnce(loginResponse())
      .mockResolvedValueOnce(jsonResponse([]));

    render(<App />);

    expect(await screen.findByText("No academic items yet")).toBeInTheDocument();
  });

  it("runs mock sync and renders extracted items", async () => {
    vi.spyOn(globalThis, "fetch")
      .mockResolvedValueOnce(loginResponse())
      .mockResolvedValueOnce(jsonResponse([]))
      .mockResolvedValueOnce(
        jsonResponse({
          source_emails_processed: 3,
          academic_emails_found: 2,
          items_created: 1,
        }),
      )
      .mockResolvedValueOnce(itemsResponse())
      .mockResolvedValueOnce(sourceResponse());

    render(<App />);

    await userEvent.click(await screen.findByRole("button", { name: "Run mock sync" }));

    expect(await screen.findByText("Submit CS201 Assignment 3")).toBeInTheDocument();
    await waitFor(() => {
      expect(screen.getByText("CS201 Assignment 3 due Friday")).toBeInTheDocument();
    });
  });
});
