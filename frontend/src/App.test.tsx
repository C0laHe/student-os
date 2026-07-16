import { render, screen, waitFor, within } from "@testing-library/react";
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

function configuredLoginResponse(): Response {
  return jsonResponse({
    authorization_url:
      "https://accounts.google.com/o/oauth2/v2/auth?client_id=test-client&scope=https%3A%2F%2Fwww.googleapis.com%2Fauth%2Fgmail.readonly",
    configured: true,
    message: "Google OAuth is configured. Connect Gmail to start real inbox sync.",
  });
}

function itemsResponse(): Response {
  return jsonResponse([
    {
      id: 1,
      item_type: "assignment_exam",
      title: "Submit CS201 Assignment 3",
      summary:
        "Assignment 3 is available and must be submitted by the Friday deadline. Review the starter code and rubric before uploading your work.",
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
    {
      id: 2,
      item_type: "information",
      title: "HIST110 lecture moved to Humanities 204",
      summary: "The next HIST110 lecture will meet in Humanities 204 instead of Humanities 101.",
      course: "HIST110",
      due_at: null,
      action_required: "Go to Humanities 204 for the lecture.",
      confidence: 0.91,
      status: "new",
      source_email: {
        id: 2,
        gmail_message_id: "mock-history-lecture-room",
        sender: "History Department <history@university.edu>",
        subject: "HIST110 lecture room change",
        received_at: "2026-07-11T14:15:00",
        snippet: "Monday's lecture will meet in Humanities 204.",
      },
    },
    {
      id: 3,
      item_type: "assignment_exam",
      title: "Complete CHEM120 lab safety checklist",
      summary: "CHEM120 students need to complete the required lab safety checklist.",
      course: "CHEM120",
      due_at: "2026-07-14T09:00:00",
      action_required: "Complete the lab safety checklist before the next lab session.",
      confidence: 0.94,
      status: "new",
      source_email: {
        id: 3,
        gmail_message_id: "mock-chem-lab-checklist",
        sender: "Chemistry Lab <chem-lab@university.edu>",
        subject: "CHEM120 lab safety checklist required",
        received_at: "2026-07-12T16:45:00",
        snippet: "Complete the safety checklist before your next lab session.",
      },
    },
    {
      id: 4,
      item_type: "other",
      title: "Optional library research workshop",
      summary: "The library is offering an optional workshop about finding academic sources.",
      course: null,
      due_at: null,
      action_required: null,
      confidence: 0.82,
      status: "new",
      source_email: {
        id: 4,
        gmail_message_id: "mock-library-workshop",
        sender: "University Library <library@university.edu>",
        subject: "Research workshop available this week",
        received_at: "2026-07-13T10:20:00",
        snippet: "The library is offering an optional research skills workshop this week.",
      },
    },
    {
      id: 5,
      item_type: "other",
      title: "Reply about office hours",
      summary: "Taylor Smith asked you to confirm whether Thursday at 2 PM works.",
      course: null,
      due_at: null,
      action_required: "Reply to confirm whether Thursday at 2 PM works.",
      confidence: 0.87,
      status: "new",
      source_email: {
        id: 5,
        gmail_message_id: "mock-office-hours-reply",
        sender: "Taylor Smith <taylor.smith@university.edu>",
        subject: "Re: Office hours this week",
        received_at: "2026-07-13T09:05:00",
        snippet: "Can you confirm whether Thursday at 2 PM works for you?",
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
  window.history.pushState({}, "", "/");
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

  it("moves Gmail connection into settings when OAuth is configured", async () => {
    vi.spyOn(globalThis, "fetch")
      .mockResolvedValueOnce(configuredLoginResponse())
      .mockResolvedValueOnce(jsonResponse([]));

    render(<App />);

    await screen.findByText("No academic items yet");
    expect(screen.queryByRole("link", { name: "Connect Gmail" })).not.toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Run mock sync" })).not.toBeInTheDocument();

    await userEvent.click(screen.getByRole("link", { name: "Settings" }));

    expect(await screen.findByRole("heading", { name: "Settings" })).toBeInTheDocument();
    const connectLink = screen.getByRole("link", { name: "Connect Gmail" });
    expect(connectLink).toHaveAttribute(
      "href",
      "https://accounts.google.com/o/oauth2/v2/auth?client_id=test-client&scope=https%3A%2F%2Fwww.googleapis.com%2Fauth%2Fgmail.readonly",
    );
    expect(screen.getByText("Read-only Gmail access")).toBeInTheDocument();
  });

  it("opens the header profile menu with settings and user links", async () => {
    vi.spyOn(globalThis, "fetch")
      .mockResolvedValueOnce(configuredLoginResponse())
      .mockResolvedValueOnce(jsonResponse([]));

    render(<App />);

    await screen.findByText("No academic items yet");
    expect(screen.queryByRole("navigation", { name: "Profile menu" })).not.toBeInTheDocument();

    await userEvent.click(screen.getByRole("button", { name: "Open mobile navigation menu" }));

    const profileMenu = screen.getByRole("navigation", { name: "Profile menu" });
    expect(within(profileMenu).getByRole("link", { name: "Settings" })).toHaveAttribute(
      "href",
      "#settings",
    );
    expect(within(profileMenu).getByRole("link", { name: "Alex Chen" })).toHaveAttribute(
      "href",
      "#",
    );
  });

  it("marks the profile menu button as mobile navigation", async () => {
    vi.spyOn(globalThis, "fetch")
      .mockResolvedValueOnce(configuredLoginResponse())
      .mockResolvedValueOnce(jsonResponse([]));

    render(<App />);

    const menuButton = await screen.findByRole("button", { name: "Open mobile navigation menu" });
    expect(menuButton).toHaveClass("mobile-menu-button");
  });

  it("runs mock sync and renders extracted items", async () => {
    vi.spyOn(globalThis, "fetch")
      .mockResolvedValueOnce(loginResponse())
      .mockResolvedValueOnce(jsonResponse([]))
      .mockResolvedValueOnce(
        jsonResponse({
          source_emails_processed: 7,
          academic_emails_found: 6,
          items_created: 6,
        }),
      )
      .mockResolvedValueOnce(itemsResponse())
      .mockResolvedValueOnce(sourceResponse());

    render(<App />);

    await userEvent.click(await screen.findByRole("button", { name: "Run mock sync" }));

    expect(await screen.findAllByText("Submit CS201 Assignment 3")).toHaveLength(2);
    expect(
      screen.getByText(
        "Assignment 3 is available and must be submitted by the Friday deadline. Review the starter code and rubric before...",
      ),
    ).toBeInTheDocument();
    expect(
      screen.queryByText(
        "Assignment 3 is available and must be submitted by the Friday deadline. Review the starter code and rubric before uploading your work.",
      ),
    ).not.toBeInTheDocument();
    expect(screen.getByText("HIST110 lecture moved to Humanities 204")).toBeInTheDocument();
    expect(screen.getAllByText("Complete CHEM120 lab safety checklist")).toHaveLength(2);
    expect(screen.getByText("Optional library research workshop")).toBeInTheDocument();
    expect(screen.getByText("Reply about office hours")).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: "Deadlines" })).toBeInTheDocument();
    expect(screen.getByText("Jul 17, 11:59 PM")).toBeInTheDocument();
    expect(screen.getAllByText("Jul 10, 9:30 AM").length).toBeGreaterThanOrEqual(2);
    expect(screen.getAllByText("Action needed").length).toBeGreaterThan(0);
    expect(screen.getByText("Reply needed")).toBeInTheDocument();
    await waitFor(() => {
      expect(screen.getByText("CS201 Assignment 3 due Friday")).toBeInTheDocument();
    });
    expect(
      screen.getByRole("link", {
        name: "CS201 Assignment 3 due Friday",
      }),
    ).toHaveAttribute("href", "https://mail.google.com/mail/u/0/#all/mock-cs201-assignment-3");
  });

  it("runs real Gmail sync after OAuth redirects back connected", async () => {
    window.history.pushState({}, "", "/?google_auth=connected");
    vi.spyOn(globalThis, "fetch")
      .mockResolvedValueOnce(configuredLoginResponse())
      .mockResolvedValueOnce(jsonResponse([]))
      .mockResolvedValueOnce(
        jsonResponse({
          source_emails_processed: 1,
          academic_emails_found: 1,
          items_created: 1,
        }),
      )
      .mockResolvedValueOnce(itemsResponse())
      .mockResolvedValueOnce(sourceResponse());

    render(<App />);

    expect(await screen.findByText("Processed 1 emails, found 1 academic messages, created 1 new items.")).toBeInTheDocument();
    expect(screen.getAllByText("Submit CS201 Assignment 3")).toHaveLength(2);
  });

  it("filters the inbox from metric cards and toggles back to all items", async () => {
    vi.spyOn(globalThis, "fetch")
      .mockResolvedValueOnce(loginResponse())
      .mockResolvedValueOnce(itemsResponse())
      .mockResolvedValue(sourceResponse());

    render(<App />);

    expect(await screen.findByText("Complete CHEM120 lab safety checklist")).toBeInTheDocument();

    await userEvent.click(screen.getByRole("button", { name: "Assignments & exams 2" }));

    expect(screen.getAllByText("Complete CHEM120 lab safety checklist")).toHaveLength(2);
    expect(screen.getAllByText("Submit CS201 Assignment 3")).toHaveLength(2);
    expect(screen.queryByText("HIST110 lecture moved to Humanities 204")).not.toBeInTheDocument();
    expect(screen.queryByText("Optional library research workshop")).not.toBeInTheDocument();
    expect(screen.queryByText("Reply about office hours")).not.toBeInTheDocument();

    await userEvent.click(screen.getByRole("button", { name: "Assignments & exams 2" }));

    expect(screen.getAllByText("Submit CS201 Assignment 3")).toHaveLength(2);
    expect(screen.getByText("HIST110 lecture moved to Humanities 204")).toBeInTheDocument();
    expect(screen.getAllByText("Complete CHEM120 lab safety checklist")).toHaveLength(2);
    expect(screen.getByText("Optional library research workshop")).toBeInTheDocument();
    expect(screen.getByText("Reply about office hours")).toBeInTheDocument();
  });
});
