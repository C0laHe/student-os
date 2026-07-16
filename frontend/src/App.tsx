import { useEffect, useMemo, useState } from "react";
import {
  CalendarDays,
  ChevronDown,
  ClipboardCheck,
  Info,
  MoreHorizontal,
  Settings,
  ShieldCheck,
  User,
} from "lucide-react";

import {
  getAcademicItems,
  getGoogleLoginStatus,
  getSourceEmail,
  syncMockEmails,
  syncRealEmails,
} from "./api";
import type { AcademicItem, GoogleLoginResponse, SourceEmailDetail, SyncSummary } from "./types";

const itemLabels = {
  assignment_exam: "Assignments & exams",
  information: "Information",
  other: "Other",
};

const metricFilters = [
  { type: "assignment_exam", label: "Assignments & exams", Icon: ClipboardCheck },
  { type: "information", label: "Info", Icon: Info },
  { type: "other", label: "Other", Icon: MoreHorizontal },
] as const;

function formatDateTime(value: string | null): string {
  if (!value) {
    return "No due date";
  }

  return new Intl.DateTimeFormat(undefined, {
    month: "short",
    day: "numeric",
    hour: "numeric",
    minute: "2-digit",
  }).format(new Date(value));
}

function formatInboxSummary(summary: string): string {
  const compactSummary = summary.trim().replace(/\s+/g, " ");
  const maxLength = 115;

  if (compactSummary.length <= maxLength) {
    return compactSummary;
  }

  return `${compactSummary.slice(0, maxLength).replace(/\s+\S*$/, "")}...`;
}

function getGmailMessageUrl(messageId: string): string {
  return `https://mail.google.com/mail/u/0/#all/${encodeURIComponent(messageId)}`;
}

function getCategoryLabel(item: AcademicItem): string {
  if (item.item_type === "information") {
    return "Info";
  }

  if (item.item_type === "other") {
    return "Other";
  }

  const searchableText = `${item.title} ${item.source_email.subject}`.toLowerCase();
  if (searchableText.includes("exam") || searchableText.includes("midterm")) {
    return "Exam";
  }

  return "Assignment";
}

function getAttentionLabel(item: AcademicItem): string | null {
  const searchableText = `${item.title} ${item.source_email.subject}`.toLowerCase();
  if (searchableText.includes("reply") || item.action_required?.toLowerCase().includes("reply")) {
    return "Reply needed";
  }

  if (item.action_required) {
    return "Action needed";
  }

  return null;
}

function getCurrentView(): "inbox" | "settings" {
  return window.location.hash === "#settings" ? "settings" : "inbox";
}

function App() {
  const [loginStatus, setLoginStatus] = useState<GoogleLoginResponse | null>(null);
  const [items, setItems] = useState<AcademicItem[]>([]);
  const [selectedItem, setSelectedItem] = useState<AcademicItem | null>(null);
  const [sourceEmail, setSourceEmail] = useState<SourceEmailDetail | null>(null);
  const [syncSummary, setSyncSummary] = useState<SyncSummary | null>(null);
  const [activeFilter, setActiveFilter] = useState<AcademicItem["item_type"] | null>(null);
  const [currentView, setCurrentView] = useState<"inbox" | "settings">(getCurrentView);
  const [isProfileMenuOpen, setIsProfileMenuOpen] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [isSyncing, setIsSyncing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const counts = useMemo(
    () => ({
      assignmentExams: items.filter((item) => item.item_type === "assignment_exam").length,
      information: items.filter((item) => item.item_type === "information").length,
      other: items.filter((item) => item.item_type === "other").length,
    }),
    [items],
  );

  const deadlineItems = useMemo(
    () =>
      items
        .filter((item) => item.due_at)
        .sort((first, second) => {
          if (!first.due_at || !second.due_at) {
            return 0;
          }

          return new Date(first.due_at).getTime() - new Date(second.due_at).getTime();
        }),
    [items],
  );

  const filteredItems = useMemo(() => {
    if (!activeFilter) {
      return items;
    }

    return items.filter((item) => item.item_type === activeFilter);
  }, [activeFilter, items]);

  useEffect(() => {
    if (filteredItems.length === 0) {
      setSelectedItem(null);
      return;
    }

    if (!selectedItem || !filteredItems.some((item) => item.id === selectedItem.id)) {
      setSelectedItem(filteredItems[0]);
    }
  }, [filteredItems, selectedItem]);

  async function loadDashboard() {
    setError(null);
    const [status, academicItems] = await Promise.all([
      getGoogleLoginStatus(),
      getAcademicItems(),
    ]);
    setLoginStatus(status);
    setItems(academicItems);
    setSelectedItem((current) => current ?? academicItems[0] ?? null);
  }

  useEffect(() => {
    loadDashboard()
      .catch((caught: unknown) => {
        setError(caught instanceof Error ? caught.message : "Unable to load Student OS.");
      })
      .finally(() => setIsLoading(false));
  }, []);

  useEffect(() => {
    function handleHashChange() {
      setCurrentView(getCurrentView());
      setIsProfileMenuOpen(false);
    }

    window.addEventListener("hashchange", handleHashChange);
    return () => window.removeEventListener("hashchange", handleHashChange);
  }, []);

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    if (params.get("google_auth") !== "connected") {
      return;
    }

    let cancelled = false;
    setIsSyncing(true);
    setError(null);

    syncRealEmails()
      .then(async (summary) => {
        if (cancelled) {
          return;
        }

        setSyncSummary(summary);
        const academicItems = await getAcademicItems();
        if (cancelled) {
          return;
        }

        setItems(academicItems);
        setActiveFilter(null);
        setSelectedItem(academicItems[0] ?? null);
        window.history.replaceState({}, "", window.location.pathname);
      })
      .catch((caught: unknown) => {
        if (!cancelled) {
          setError(caught instanceof Error ? caught.message : "Gmail sync failed.");
        }
      })
      .finally(() => {
        if (!cancelled) {
          setIsSyncing(false);
        }
      });

    return () => {
      cancelled = true;
    };
  }, []);

  useEffect(() => {
    if (!selectedItem) {
      setSourceEmail(null);
      return;
    }

    getSourceEmail(selectedItem.source_email.gmail_message_id)
      .then(setSourceEmail)
      .catch((caught: unknown) => {
        setError(caught instanceof Error ? caught.message : "Unable to load source email.");
      });
  }, [selectedItem]);

  async function handleMockSync() {
    setIsSyncing(true);
    setError(null);

    try {
      const summary = await syncMockEmails();
      setSyncSummary(summary);
      const academicItems = await getAcademicItems();
      setItems(academicItems);
      setActiveFilter(null);
      setSelectedItem(academicItems[0] ?? null);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Mock sync failed.");
    } finally {
      setIsSyncing(false);
    }
  }

  return (
    <div className="app-frame">
      <header className="app-header" aria-label="Student OS toolbar">
        <a className="brand-lockup" href="/" aria-label="Student OS home">
          Student OS
        </a>

        <div className="header-actions">
          <a
            aria-current={currentView === "settings" ? "page" : undefined}
            className="header-link"
            href="#settings"
          >
            <Settings size={18} strokeWidth={2.2} />
            <span>Settings</span>
          </a>
          <a className="header-link" href="#">
            <User size={18} strokeWidth={2.2} />
            <span>Alex Chen</span>
          </a>
        </div>
        <button
          aria-expanded={isProfileMenuOpen}
          aria-label="Open mobile navigation menu"
          className="mobile-menu-button"
          onClick={() => setIsProfileMenuOpen((isOpen) => !isOpen)}
          type="button"
        >
          <ChevronDown size={16} strokeWidth={2.4} />
        </button>
        {isProfileMenuOpen ? (
          <nav className="profile-menu" aria-label="Profile menu">
            <a
              aria-current={currentView === "settings" ? "page" : undefined}
              className="profile-menu-link"
              href="#settings"
            >
              <Settings size={18} strokeWidth={2.2} />
              <span>Settings</span>
            </a>
            <a className="profile-menu-link" href="#">
              <User size={18} strokeWidth={2.2} />
              <span>Alex Chen</span>
            </a>
          </nav>
        ) : null}
      </header>

      <main className="app-shell">
        {currentView === "settings" ? (
          <>
            <section className="topbar settings-topbar" aria-label="Student OS settings overview">
              <a className="back-link" href="/">
                Back to inbox
              </a>
              <h1>Settings</h1>
            </section>

            {error ? <div className="notice error">{error}</div> : null}

            <section className="settings-panel" aria-label="Email connection settings">
              <div className="settings-panel-icon" aria-hidden="true">
                <ShieldCheck size={30} strokeWidth={2.1} />
              </div>
              <div className="settings-panel-copy">
                <p className="eyebrow">Email connection</p>
                <h2>Read-only Gmail access</h2>
                <p>
                  Connect Gmail so Student OS can fetch recent messages, summarize academic
                  updates, and extract deadlines without sending, editing, or deleting email.
                </p>
              </div>
              {loginStatus?.configured && loginStatus.authorization_url ? (
                <a className="primary-action" href={loginStatus.authorization_url}>
                  Connect Gmail
                </a>
              ) : (
                <div className="settings-disabled-action">
                  Google OAuth is not configured yet.
                </div>
              )}
            </section>
          </>
        ) : (
          <>
            <section className="topbar" aria-label="Student OS overview">
              <h1>Academic inbox, organized by what needs attention.</h1>
            </section>

            <section className="toolbar" aria-label="Dashboard actions">
              <div className="sync-status" aria-hidden="true">
                <ClipboardCheck size={30} strokeWidth={2.1} />
              </div>
              <div>
                <strong>{loginStatus?.configured ? "Gmail ready" : "Mock mode"}</strong>
                <p className="sync-note">
                  {syncSummary
                    ? `Processed ${syncSummary.source_emails_processed} emails, found ${syncSummary.academic_emails_found} academic messages, created ${syncSummary.items_created} new items.`
                    : (loginStatus?.message ?? "Use mock sync to populate the local dashboard.")}
                </p>
              </div>
              {loginStatus?.configured ? (
                <a className="secondary-action" href="#settings">
                  Email settings
                </a>
              ) : (
                <button className="primary-action" onClick={handleMockSync} disabled={isSyncing}>
                  {isSyncing ? "Syncing..." : "Run mock sync"}
                </button>
              )}
              <p className="sync-caption">
                {loginStatus?.configured
                  ? "Connect or reconnect Gmail from Settings."
                  : "Simulates fetching and organizing new emails."}
              </p>
            </section>

            {error ? <div className="notice error">{error}</div> : null}

            <section className="metric-grid" aria-label="Academic item summary">
          {metricFilters.map((metric) => {
            const count =
              metric.type === "assignment_exam"
                ? counts.assignmentExams
                : metric.type === "information"
                  ? counts.information
                  : counts.other;
            const isActive = activeFilter === metric.type;
            const Icon = metric.Icon;

            return (
              <button
                aria-pressed={isActive}
                className={`metric-card ${isActive ? "active" : ""}`}
                key={metric.type}
                onClick={() => setActiveFilter(isActive ? null : metric.type)}
              >
                <span className={`metric-icon ${metric.type}`} aria-hidden="true">
                  <Icon size={22} strokeWidth={2.4} />
                </span>
                <span className="metric-copy">
                  <span className="metric-label">{metric.label}</span>
                </span>
                <strong className="metric-count">{count}</strong>
              </button>
            );
          })}
            </section>

            <section className="dashboard-grid">
          <div className="inbox-column">
            <div className="item-list" aria-label="Extracted academic items">
              <div className="section-heading">
                <h2>Inbox digest</h2>
                <span>
                  {activeFilter ? itemLabels[activeFilter] : "All"} / {filteredItems.length} items
                </span>
              </div>

              <div className="item-table-head" aria-hidden="true">
                <span>Category</span>
                <span>Message</span>
                <span>Course</span>
                <span>From</span>
                <span>Received</span>
              </div>

              {isLoading ? (
                <p className="empty-state">Loading dashboard...</p>
              ) : items.length === 0 ? (
                <div className="empty-state">
                  <strong>No academic items yet</strong>
                  <p>Run mock sync to test the full local workflow before adding Gmail credentials.</p>
                </div>
              ) : filteredItems.length === 0 ? (
                <div className="empty-state">
                  <strong>
                    No {activeFilter ? itemLabels[activeFilter].toLowerCase() : "matching"} items
                  </strong>
                  <p>Select the active summary box again to return to the full inbox.</p>
                </div>
              ) : (
                filteredItems.map((item) => {
                  const attentionLabel = getAttentionLabel(item);

                  return (
                    <button
                      className={`item-row ${selectedItem?.id === item.id ? "selected" : ""}`}
                      key={item.id}
                      onClick={() => setSelectedItem(item)}
                    >
                      <span className={`type-pill ${item.item_type}`}>
                        {getCategoryLabel(item)}
                      </span>
                      <span className="item-main">
                        <span className="item-title-line">
                          <strong>{item.title}</strong>
                          {attentionLabel ? (
                            <span className="attention-pill">{attentionLabel}</span>
                          ) : null}
                        </span>
                        <span className="item-summary">{formatInboxSummary(item.summary)}</span>
                      </span>
                      <span className="item-course">{item.course ?? "General"}</span>
                      <span className="item-from">
                        {item.source_email.sender.split("<")[0].trim()}
                      </span>
                      <time className="item-received" dateTime={item.source_email.received_at}>
                        {formatDateTime(item.source_email.received_at)}
                      </time>
                    </button>
                  );
                })
              )}
            </div>

            <aside className="source-panel" aria-label="Source email preview">
              <div className="section-heading">
                <h2>Source email</h2>
                {selectedItem ? (
                  <span>{Math.round(selectedItem.confidence * 100)}% confidence</span>
                ) : null}
              </div>

              {selectedItem && sourceEmail ? (
                <div className="source-body">
                  <p className="eyebrow">{sourceEmail.sender}</p>
                  <h3>
                    <a
                      className="source-subject-link"
                      href={getGmailMessageUrl(sourceEmail.gmail_message_id)}
                      rel="noreferrer"
                      target="_blank"
                    >
                      {sourceEmail.subject}
                    </a>
                  </h3>
                  <time>{formatDateTime(sourceEmail.received_at)}</time>
                  <p>{sourceEmail.body_text}</p>
                  {selectedItem.action_required ? (
                    <div className="action-box">
                      <span>Action</span>
                      <p>{selectedItem.action_required}</p>
                    </div>
                  ) : null}
                </div>
              ) : (
                <p className="empty-state">Select an item to review the source message.</p>
              )}
            </aside>
          </div>

          <aside className="deadline-panel" aria-label="Deadlines">
            <div className="section-heading">
              <h2>Deadlines</h2>
              <CalendarDays size={20} strokeWidth={2.2} aria-hidden="true" />
            </div>

            {deadlineItems.length === 0 ? (
              <p className="empty-state">No deadlines found yet.</p>
            ) : (
              <div className="deadline-list">
                {deadlineItems.map((item) => (
                  <button
                    className={`deadline-row ${selectedItem?.id === item.id ? "selected" : ""}`}
                    key={item.id}
                    onClick={() => setSelectedItem(item)}
                  >
                    <strong>{item.title}</strong>
                    <span>{formatDateTime(item.due_at)}</span>
                    <small>{item.course ?? "General"}</small>
                  </button>
                ))}
              </div>
            )}
          </aside>
            </section>
          </>
        )}
      </main>
    </div>
  );
}

export default App;
