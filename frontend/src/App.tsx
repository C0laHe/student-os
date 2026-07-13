import { useEffect, useMemo, useState } from "react";

import {
  getAcademicItems,
  getGoogleLoginStatus,
  getSourceEmail,
  syncMockEmails,
} from "./api";
import type { AcademicItem, GoogleLoginResponse, SourceEmailDetail, SyncSummary } from "./types";

const itemLabels = {
  action_item: "Action item",
  deadline: "Deadline",
  information: "Information",
  other: "Other",
};

const metricFilters = [
  { type: "deadline", label: "Deadlines" },
  { type: "action_item", label: "Actions" },
  { type: "information", label: "Info" },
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

function App() {
  const [loginStatus, setLoginStatus] = useState<GoogleLoginResponse | null>(null);
  const [items, setItems] = useState<AcademicItem[]>([]);
  const [selectedItem, setSelectedItem] = useState<AcademicItem | null>(null);
  const [sourceEmail, setSourceEmail] = useState<SourceEmailDetail | null>(null);
  const [syncSummary, setSyncSummary] = useState<SyncSummary | null>(null);
  const [activeFilter, setActiveFilter] = useState<AcademicItem["item_type"] | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isSyncing, setIsSyncing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const counts = useMemo(
    () => ({
      deadlines: items.filter((item) => item.item_type === "deadline").length,
      actions: items.filter((item) => item.item_type === "action_item").length,
      information: items.filter((item) => item.item_type === "information").length,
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
    <main className="app-shell">
      <section className="topbar" aria-label="Student OS overview">
        <div>
          <p className="eyebrow">Student OS</p>
          <h1>Academic inbox, translated into tasks.</h1>
        </div>
        <div className="connection-panel">
          <span className={loginStatus?.configured ? "status-dot connected" : "status-dot"} />
          <div>
            <strong>{loginStatus?.configured ? "Gmail connected" : "Mock mode"}</strong>
            <p>{loginStatus?.message ?? "Checking backend connection..."}</p>
          </div>
        </div>
      </section>

      <section className="toolbar" aria-label="Dashboard actions">
        <button className="primary-action" onClick={handleMockSync} disabled={isSyncing}>
          {isSyncing ? "Syncing..." : "Run mock sync"}
        </button>
        {syncSummary ? (
          <p className="sync-note">
            Processed {syncSummary.source_emails_processed} emails, found{" "}
            {syncSummary.academic_emails_found} academic messages, created{" "}
            {syncSummary.items_created} new items.
          </p>
        ) : (
          <p className="sync-note">Use mock sync to populate the local dashboard.</p>
        )}
      </section>

      {error ? <div className="notice error">{error}</div> : null}

      <section className="metric-grid" aria-label="Academic item summary">
        {metricFilters.map((metric) => {
          const count =
            metric.type === "deadline"
              ? counts.deadlines
              : metric.type === "action_item"
                ? counts.actions
                : counts.information;
          const isActive = activeFilter === metric.type;

          return (
            <button
              aria-pressed={isActive}
              className={`metric-card ${isActive ? "active" : ""}`}
              key={metric.type}
              onClick={() => setActiveFilter(isActive ? null : metric.type)}
            >
              <span>{metric.label}</span>
              <strong>{count}</strong>
            </button>
          );
        })}
      </section>

      <section className="workspace">
        <div className="item-list" aria-label="Extracted academic items">
          <div className="section-heading">
            <h2>Inbox digest</h2>
            <span>
              {activeFilter ? itemLabels[activeFilter] : "All"} / {filteredItems.length} items
            </span>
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
              <strong>No {activeFilter ? itemLabels[activeFilter].toLowerCase() : "matching"} items</strong>
              <p>Select the active summary box again to return to the full inbox.</p>
            </div>
          ) : (
            filteredItems.map((item) => (
              <button
                className={`item-row ${selectedItem?.id === item.id ? "selected" : ""}`}
                key={item.id}
                onClick={() => setSelectedItem(item)}
              >
                <span className={`type-pill ${item.item_type}`}>{itemLabels[item.item_type]}</span>
                <strong>{item.title}</strong>
                <p>{item.summary}</p>
                <footer>
                  <span>{item.course ?? "General"}</span>
                  <span>{formatDateTime(item.due_at)}</span>
                </footer>
              </button>
            ))
          )}
        </div>

        <aside className="source-panel" aria-label="Source email preview">
          <div className="section-heading">
            <h2>Source email</h2>
            {selectedItem ? <span>{Math.round(selectedItem.confidence * 100)}% confidence</span> : null}
          </div>

          {selectedItem && sourceEmail ? (
            <div className="source-body">
              <p className="eyebrow">{sourceEmail.sender}</p>
              <h3>{sourceEmail.subject}</h3>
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
      </section>
    </main>
  );
}

export default App;
