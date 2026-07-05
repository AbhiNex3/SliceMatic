"use client";

import { useEffect, useMemo, useState } from "react";
import { buildCsv, buildDashboardMetrics, filterOrders } from "@/lib/analytics";
import { formatCurrency } from "@/lib/pricing";
import { getSupabaseBrowserClient, isSupabaseConfigured } from "@/lib/supabase";

function getMockOrders() {
  if (typeof window === "undefined") return [];
  try {
    return JSON.parse(localStorage.getItem("slicematic_mock_orders") || "[]");
  } catch {
    return [];
  }
}

function flattenMockLineItems(orders) {
  return orders.flatMap((order) => (order.line_items || []).map((item) => ({ ...item, order_id: order.id })));
}

function downloadCsv(filename, csv) {
  const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.setAttribute("download", filename);
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
}

export default function AdminDashboard() {
  const [session, setSession] = useState(null);
  const [orders, setOrders] = useState([]);
  const [lineItems, setLineItems] = useState([]);
  const [funnelLogs, setFunnelLogs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [filters, setFilters] = useState({ paymentMode: "All", startDate: "", endDate: "" });

  const [fileContent, setFileContent] = useState("");
  const [previewItems, setPreviewItems] = useState([]);
  const [uploadStatus, setUploadStatus] = useState({ type: "", message: "" });
  const [isUploading, setIsUploading] = useState(false);

  useEffect(() => {
    let unsubscribe;

    async function initialise() {
      if (!isSupabaseConfigured()) {
        const mockOrders = getMockOrders();
        setOrders(mockOrders);
        setLineItems(flattenMockLineItems(mockOrders));
        
        const localLogs = JSON.parse(localStorage.getItem("slicematic_validation_logs") || "[]");
        setFunnelLogs(localLogs.filter(log => log.event_type === "funnel_step"));
        
        setLoading(false);
        return;
      }

      const supabase = getSupabaseBrowserClient();
      const {
        data: { session: currentSession },
      } = await supabase.auth.getSession();
      setSession(currentSession || null);

      const authListener = supabase.auth.onAuthStateChange((_event, nextSession) => {
        setSession(nextSession || null);
      });
      unsubscribe = authListener.data.subscription.unsubscribe;

      if (!currentSession) {
        setLoading(false);
        return;
      }

      const { data: ordersData, error: ordersError } = await supabase
        .from("orders")
        .select("id, created_at, customer_name, phone, quantity, payment_mode, subtotal, discount, gst, total, ai_recommendation")
        .order("created_at", { ascending: false });

      if (ordersError) {
        setError(ordersError.message);
        setLoading(false);
        return;
      }

      const { data: lineData, error: lineError } = await supabase
        .from("order_line_items")
        .select("order_id, category, item_code, item_name, quantity, unit_price")
        .order("created_at", { ascending: false });

      if (lineError) {
        setError(lineError.message);
        setLoading(false);
        return;
      }

      const { data: funnelData, error: funnelError } = await supabase
        .from("validation_logs")
        .select("id, event_type, message, created_at")
        .eq("event_type", "funnel_step")
        .order("created_at", { ascending: true });

      setOrders(ordersData || []);
      setLineItems(lineData || []);
      setFunnelLogs(funnelData || []);
      setLoading(false);
    }

    initialise();
    return () => {
      if (unsubscribe) unsubscribe();
    };
  }, []);

  const filteredOrders = useMemo(() => filterOrders(orders, filters), [orders, filters]);
  const filteredOrderIds = useMemo(() => new Set(filteredOrders.map((order) => order.id)), [filteredOrders]);
  const filteredLineItems = useMemo(
    () => lineItems.filter((item) => filteredOrderIds.has(item.order_id)),
    [lineItems, filteredOrderIds]
  );
  const metrics = useMemo(() => buildDashboardMetrics(filteredOrders, filteredLineItems), [filteredOrders, filteredLineItems]);

  const funnelMetrics = useMemo(() => {
    const funnelSteps = ["Customer", "Menu", "Bill", "Payment", "Done"];
    const parsedEvents = funnelLogs.map(log => {
      try {
        return {
          ...log,
          data: JSON.parse(log.message)
        };
      } catch {
        return null;
      }
    }).filter(Boolean);

    const sessionSteps = {};
    parsedEvents.forEach(evt => {
      const { sessionId, stepName } = evt.data;
      if (!sessionId || !stepName) return;
      if (!sessionSteps[sessionId]) {
        sessionSteps[sessionId] = new Set();
      }
      sessionSteps[sessionId].add(stepName);
    });

    const stepCounts = {
      Customer: 0,
      Menu: 0,
      Bill: 0,
      Payment: 0,
      Done: 0
    };

    Object.values(sessionSteps).forEach(stepsSet => {
      funnelSteps.forEach(stepName => {
        if (stepsSet.has(stepName)) {
          stepCounts[stepName]++;
        }
      });
    });

    return funnelSteps.map((stepName, index) => {
      const count = stepCounts[stepName] || 0;
      const baseCount = stepCounts["Customer"] || 0;
      
      const overallConversion = baseCount > 0 ? ((count / baseCount) * 100).toFixed(1) : "0.0";

      let stepToStepConversion = "100.0";
      let dropOffRate = "0.0";
      if (index > 0) {
        const prevStepName = funnelSteps[index - 1];
        const prevCount = stepCounts[prevStepName] || 0;
        if (prevCount > 0) {
          const rate = (count / prevCount) * 100;
          stepToStepConversion = rate.toFixed(1);
          dropOffRate = (100 - rate).toFixed(1);
        } else {
          stepToStepConversion = "0.0";
          dropOffRate = "100.0";
        }
      }

      return {
        stepName,
        count,
        overallConversion,
        stepToStepConversion,
        dropOffRate
      };
    });
  }, [funnelLogs]);

  async function handleLogout() {
    const supabase = getSupabaseBrowserClient();
    if (!supabase) return;
    await supabase.auth.signOut();
    window.location.href = "/auth/login";
  }

  async function handleDownloadValidationLogs() {
    try {
      let logs = [];
      if (isSupabaseConfigured()) {
        const supabase = getSupabaseBrowserClient();
        const { data, error: logsError } = await supabase
          .from("validation_logs")
          .select("id, event_type, message, created_at")
          .order("created_at", { ascending: false });
        if (logsError) throw logsError;
        logs = data || [];
      } else {
        logs = JSON.parse(localStorage.getItem("slicematic_validation_logs") || "[]");
      }

      if (logs.length === 0) {
        alert("No validation logs available to download.");
        return;
      }

      const headerRow = "Log ID,Event Type,Message,Timestamp\n";
      const bodyRows = logs.map((log) => {
        const id = `"${log.id || ""}"`;
        const type = `"${log.event_type || ""}"`;
        const msg = `"${(log.message || "").replace(/"/g, '""')}"`;
        const ts = `"${log.created_at || ""}"`;
        return `${id},${type},${msg},${ts}`;
      }).join("\n");

      downloadCsv("validation_logs.csv", headerRow + bodyRows);
    } catch (err) {
      alert("Failed to download validation logs: " + err.message);
    }
  }

  function handleFileChange(event) {
    const file = event.target.files[0];
    if (!file) return;

    const reader = new FileReader();
    reader.onload = (e) => {
      const text = e.target.result;
      setFileContent(text);
      parseAndPreview(text);
    };
    reader.readAsText(file);
  }

  function parseAndPreview(text) {
    const lines = text.split("\n").map(l => l.trim()).filter(Boolean);
    const items = [];
    for (const line of lines) {
      const parts = line.split(";");
      if (parts.length >= 3) {
        const code = parts[0].trim();
        const name = parts[1].trim();
        const price = parseFloat(parts[2].trim());
        if (code && name && !isNaN(price)) {
          let category = "pizza";
          const firstChar = code.toUpperCase().charAt(0);
          if (firstChar === "B") category = "base";
          else if (firstChar === "T") category = "topping";
          items.push({ code, category, name, price });
        }
      }
    }
    setPreviewItems(items);
    if (items.length === 0) {
      setUploadStatus({ type: "error", message: "No valid menu items found in file. Format must be: code;name;price" });
    } else {
      setUploadStatus({ type: "success", message: `Parsed ${items.length} items. Preview them below and click sync.` });
    }
  }

  async function handleSyncMenu() {
    if (previewItems.length === 0) return;
    setIsUploading(true);
    setUploadStatus({ type: "info", message: "Syncing to database..." });

    try {
      if (!isSupabaseConfigured()) {
        throw new Error("Database is not configured. Configurator is disabled in demo mode.");
      }

      const supabase = getSupabaseBrowserClient();
      const { error: upsertError } = await supabase
        .from("menu_items")
        .upsert(previewItems, { onConflict: "code" });

      if (upsertError) throw upsertError;

      setUploadStatus({ type: "success", message: `Successfully synced ${previewItems.length} menu items to database!` });
      setPreviewItems([]);
      setFileContent("");
      const fileInput = document.getElementById("menu-file-input");
      if (fileInput) fileInput.value = "";
    } catch (err) {
      setUploadStatus({ type: "error", message: err.message });
    } finally {
      setIsUploading(false);
    }
  }

  return (
    <section className="panel">
      <div className="section-heading">
        <div>
          <p className="eyebrow">Admin</p>
          <h2>Orders Dashboard</h2>
        </div>
        <div className="button-row">
          <a className="inline-link" href="/">Back to ordering flow</a>
          {session && <button className="button-danger" onClick={handleLogout}>Sign out</button>}
        </div>
      </div>

      {!isSupabaseConfigured() && (
        <div className="banner info">
          Database environment variables are not configured, so the admin dashboard is running in local demo mode using browser-stored mock orders.
        </div>
      )}

      {loading && <div className="empty-card">Loading dashboard…</div>}

      {!loading && isSupabaseConfigured() && !session && (
        <div className="empty-card">
          <h3>Admin authentication required</h3>
          <p className="muted">Sign in with an admin account to access orders and analytics.</p>
          <a className="inline-link" href="/auth/login">Go to login</a>
        </div>
      )}

      {!loading && error && <div className="banner error">{error}</div>}

      {!loading && (!isSupabaseConfigured() || session) && (
        <>
          <div className="filters-row">
            <div className="filter-group">
              <label>Payment mode</label>
              <select value={filters.paymentMode} onChange={(e) => setFilters((prev) => ({ ...prev, paymentMode: e.target.value }))}>
                <option value="All">All</option>
                <option value="Cash">Cash</option>
                <option value="Card">Card</option>
                <option value="UPI">UPI</option>
              </select>
            </div>
            <div className="filter-group">
              <label>Start date</label>
              <input type="date" value={filters.startDate} onChange={(e) => setFilters((prev) => ({ ...prev, startDate: e.target.value }))} />
            </div>
            <div className="filter-group">
              <label>End date</label>
              <input type="date" value={filters.endDate} onChange={(e) => setFilters((prev) => ({ ...prev, endDate: e.target.value }))} />
            </div>
            <div className="filter-group">
              <label>Export</label>
              <div style={{ display: "flex", gap: "8px" }}>
                <button className="button" onClick={() => downloadCsv("slicematic-orders.csv", buildCsv(filteredOrders))}>Download CSV</button>
                <button className="button-secondary" style={{ padding: "10px 16px", margin: 0 }} onClick={handleDownloadValidationLogs}>Download validation logs (CSV)</button>
              </div>
            </div>
          </div>

          <div className="stats-grid">
            <article className="stat-card">
              <h3>Total revenue</h3>
              <p>{metrics.formattedRevenue}</p>
            </article>
            <article className="stat-card">
              <h3>Total orders</h3>
              <p>{metrics.orderCount}</p>
            </article>
            <article className="stat-card">
              <h3>Top-selling pizza</h3>
              <p>{metrics.topSellingPizza}</p>
            </article>
            <article className="stat-card">
              <h3>Busiest hour</h3>
              <p>{metrics.busiestHour}</p>
            </article>
          </div>

          <div className="table-card" style={{ marginTop: 24, padding: "20px" }}>
            <h3>Stepwise Funnel Analytics</h3>
            <p className="muted" style={{ marginBottom: 20 }}>
              Tracks unique user sessions progressing through the customer checkout stages. Helps identify drop-off bottlenecks in the funnel.
            </p>

            {/* Funnel Visualisation */}
            <div style={{ display: "flex", flexDirection: "row", gap: "12px", flexWrap: "wrap", marginBottom: "28px" }}>
              {funnelMetrics.map((fm, idx) => (
                <div key={idx} style={{ flex: 1, minWidth: "160px", background: "rgba(255, 255, 255, 0.02)", border: "1px solid var(--border)", borderRadius: "12px", padding: "16px", position: "relative" }}>
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "8px" }}>
                    <span style={{ fontSize: "0.85rem", fontWeight: "600", textTransform: "uppercase", color: "var(--accent)" }}>{fm.stepName}</span>
                    <span style={{ fontSize: "0.8rem", background: "rgba(255, 255, 255, 0.08)", padding: "2px 6px", borderRadius: "4px" }}>Stage {idx + 1}</span>
                  </div>
                  <div style={{ fontSize: "1.8rem", fontWeight: "700", marginBottom: "6px" }}>
                    {fm.count} <span style={{ fontSize: "0.9rem", fontWeight: "normal", color: "#64748b" }}>sessions</span>
                  </div>
                  {/* Progress Bar */}
                  <div style={{ height: "6px", width: "100%", background: "rgba(255, 255, 255, 0.05)", borderRadius: "3px", overflow: "hidden", marginBottom: "8px" }}>
                    <div style={{ height: "100%", width: `${fm.overallConversion}%`, background: "var(--accent)", transition: "width 0.5s ease-in-out" }}></div>
                  </div>
                  <div style={{ display: "flex", justifyContent: "space-between", fontSize: "0.8rem", color: "#94a3b8" }}>
                    <span>Conversion: {fm.overallConversion}%</span>
                    {idx > 0 && <span style={{ color: "#ef4444" }}>-{fm.dropOffRate}% drop</span>}
                  </div>
                </div>
              ))}
            </div>

            {/* Funnel Metrics Table */}
            <div style={{ overflowX: "auto" }}>
              <table className="orders-table">
                <thead>
                  <tr>
                    <th>Funnel Stage</th>
                    <th>Unique Sessions</th>
                    <th>Step-to-Step Conversion</th>
                    <th>Overall Conversion</th>
                    <th>Drop-off Rate</th>
                  </tr>
                </thead>
                <tbody>
                  {funnelMetrics.map((fm, idx) => (
                    <tr key={idx}>
                      <td style={{ fontWeight: "600" }}>{idx + 1}. {fm.stepName}</td>
                      <td>{fm.count}</td>
                      <td style={{ color: fm.stepToStepConversion === "100.0" && idx === 0 ? "inherit" : "var(--accent)" }}>
                        {fm.stepToStepConversion}%
                      </td>
                      <td>{fm.overallConversion}%</td>
                      <td style={{ color: parseFloat(fm.dropOffRate) > 0 ? "#ef4444" : "inherit" }}>
                        {parseFloat(fm.dropOffRate) > 0 ? `${fm.dropOffRate}%` : "—"}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div className="table-card">
            <h3>Order history</h3>
            {filteredOrders.length === 0 ? (
              <p className="muted">No orders match the selected filters.</p>
            ) : (
              <div style={{ overflowX: "auto" }}>
                <table className="orders-table">
                  <thead>
                    <tr>
                      <th>Date</th>
                      <th>Customer</th>
                      <th>Phone</th>
                      <th>Qty</th>
                      <th>Payment</th>
                      <th>Total</th>
                      <th>AI suggestion</th>
                    </tr>
                  </thead>
                  <tbody>
                    {filteredOrders.map((order) => (
                      <tr key={order.id}>
                        <td>{new Date(order.created_at).toLocaleString()}</td>
                        <td>{order.customer_name}</td>
                        <td>{order.phone}</td>
                        <td>{order.quantity}</td>
                        <td>{order.payment_mode}</td>
                        <td>{formatCurrency(order.total)}</td>
                        <td>{order.ai_recommendation || "—"}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>

          <div className="table-card" style={{ marginTop: 24, padding: "20px" }}>
            <h3>Menu Catalog Configurator</h3>
            <p className="muted" style={{ marginBottom: 16 }}>
              Upload a semicolon-delimited `.txt` file containing menu items (format: <code>code;name;price</code>) to populate or update the menu database.
            </p>

            <div className="filters-row" style={{ alignItems: "flex-end", gap: 16 }}>
              <div className="filter-group">
                <label>Select Menu File (.txt)</label>
                <input id="menu-file-input" type="file" accept=".txt" onChange={handleFileChange} style={{ background: "rgba(255, 255, 255, 0.05)", border: "1px solid var(--border)", borderRadius: "8px", padding: "6px", color: "inherit" }} />
              </div>
              <div className="filter-group">
                <button className="button" onClick={handleSyncMenu} disabled={isUploading || previewItems.length === 0}>
                  {isUploading ? "Syncing..." : "Sync to database"}
                </button>
              </div>
            </div>

            {uploadStatus.message && (
              <div className={`banner ${uploadStatus.type}`} style={{ margin: "16px 0 0 0" }}>
                {uploadStatus.message}
              </div>
            )}

            {previewItems.length > 0 && (
              <div style={{ marginTop: 16, overflowX: "auto" }}>
                <h4 style={{ margin: "0 0 10px 0" }}>Parsed File Preview</h4>
                <table className="orders-table">
                  <thead>
                    <tr>
                      <th>Code</th>
                      <th>Category</th>
                      <th>Name</th>
                      <th>Price</th>
                    </tr>
                  </thead>
                  <tbody>
                    {previewItems.map((item, idx) => (
                      <tr key={idx}>
                        <td>{item.code}</td>
                        <td style={{ textTransform: "capitalize" }}>{item.category}</td>
                        <td>{item.name}</td>
                        <td>{formatCurrency(item.price)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </>
      )}
    </section>
  );
}
