export default function PaymentSuccessPage() {
  return (
    <main id="main-content" className="page-shell" style={{ display: "flex", justifyContent: "center", alignItems: "center", minHeight: "85vh", padding: "20px" }}>
      <div className="summary-card" style={{ maxWidth: "480px", width: "100%", textAlign: "center", padding: "40px 30px", background: "rgba(15, 23, 42, 0.8)", border: "1px solid var(--border)", borderRadius: "16px", boxShadow: "0 8px 32px rgba(0,0,0,0.4)" }}>
        
        {/* Glowing Circle Accent & Tick mark */}
        <div style={{ marginBottom: "24px", display: "inline-block", position: "relative" }}>
          <div style={{
            position: "absolute",
            top: "-10px",
            left: "-10px",
            right: "-10px",
            bottom: "-10px",
            borderRadius: "50%",
            background: "rgba(34, 197, 94, 0.1)",
            zIndex: 1
          }} />
          <svg width="80" height="80" viewBox="0 0 24 24" fill="none" stroke="#22c55e" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" style={{ position: "relative", zIndex: 2 }}>
            <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14" />
            <polyline points="22 4 12 14.01 9 11.01" />
          </svg>
        </div>

        <h1 style={{ color: "#22c55e", fontSize: "2.2rem", fontWeight: 800, margin: "0 0 12px 0", letterSpacing: "-0.025em" }}>
          Payment Received
        </h1>
        
        <p className="muted" style={{ fontSize: "1.05rem", lineHeight: "1.6", marginBottom: "30px", color: "var(--muted)" }}>
          Your UPI transaction has been verified successfully. Your order is now being processed by our kitchen!
        </p>

        {/* Small green pizza related icons row */}
        <div style={{ display: "flex", justifyContent: "center", gap: "20px", marginBottom: "35px" }}>
          {/* Pizza Slice */}
          <div style={{ color: "#22c55e", opacity: 0.8, width: "32px", height: "32px" }}>
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" style={{ width: "100%", height: "100%" }}>
              <path d="M12 21L3 6.5C3.5 5.5 5 4.5 7.5 4.5C10 4.5 12 5 12 5C12 5 14 4.5 16.5 4.5C19 4.5 20.5 5.5 21 6.5L12 21Z" />
              <path d="M4 7.5C7.5 6.5 12 7 12 7C12 7 16.5 6.5 20 7.5" />
            </svg>
          </div>
          {/* Cheese */}
          <div style={{ color: "#22c55e", opacity: 0.8, width: "32px", height: "32px" }}>
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" style={{ width: "100%", height: "100%" }}>
              <path d="M3 21h18v-4H3v4z" />
              <path d="M12 17c1.5-1.5 3-1 3-1s-.5 2.5-3 3" />
            </svg>
          </div>
          {/* Tomato */}
          <div style={{ color: "#22c55e", opacity: 0.8, width: "32px", height: "32px" }}>
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" style={{ width: "100%", height: "100%" }}>
              <circle cx="12" cy="12" r="9" />
              <circle cx="9" cy="9" r="1.5" fill="currentColor" />
              <circle cx="15" cy="15" r="1.5" fill="currentColor" />
            </svg>
          </div>
        </div>

        <div className="button-row" style={{ justifyContent: "center" }}>
          <a className="button" href="/" style={{ padding: "12px 28px", textDecoration: "none", fontSize: "1rem", display: "inline-block" }}>
            Back to Home
          </a>
        </div>
      </div>
    </main>
  );
}
