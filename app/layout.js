import "./globals.css";

export const metadata = {
  title: "SliceMatic",
  description: "Full-stack pizza ordering system.",
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>
        <a href="#main-content" className="skip-link">Skip to main content</a>
        <div className="gutter-murals">
          {/* Left Gutter: Pizza Slice, Cheese, Tomato */}
          <div className="mural-left mural-1" title="Pizza slice outline">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.2" strokeLinecap="round" strokeLinejoin="round" style={{ width: "100%", height: "100%" }}>
              <path d="M12 21L3 6.5C3.5 5.5 5 4.5 7.5 4.5C10 4.5 12 5 12 5C12 5 14 4.5 16.5 4.5C19 4.5 20.5 5.5 21 6.5L12 21Z" />
              <path d="M4 7.5C7.5 6.5 12 7 12 7C12 7 16.5 6.5 20 7.5" />
              <circle cx="12" cy="11" r="1.2" fill="currentColor" />
              <circle cx="8" cy="14" r="1" fill="currentColor" />
              <circle cx="16" cy="14" r="1" fill="currentColor" />
            </svg>
          </div>
          <div className="mural-left mural-2" title="Cheese wedge outline">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.2" strokeLinecap="round" strokeLinejoin="round" style={{ width: "100%", height: "100%" }}>
              <path d="M3 21h18L18 8c-2-2-5-3-7-3L3 7v14z" />
              <circle cx="8" cy="12" r="1.5" fill="currentColor" />
              <circle cx="13" cy="10" r="1" fill="currentColor" />
              <circle cx="15" cy="16" r="1.8" fill="currentColor" />
            </svg>
          </div>
          <div className="mural-left mural-3" title="Tomato slice outline">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.2" strokeLinecap="round" strokeLinejoin="round" style={{ width: "100%", height: "100%" }}>
              <circle cx="12" cy="12" r="9" />
              <path d="M12 3v18M3 12h18" />
              <circle cx="7.5" cy="7.5" r="1.2" fill="currentColor" />
              <circle cx="16.5" cy="7.5" r="1.2" fill="currentColor" />
              <circle cx="7.5" cy="16.5" r="1.2" fill="currentColor" />
              <circle cx="16.5" cy="16.5" r="1.2" fill="currentColor" />
            </svg>
          </div>

          {/* Right Gutter: Wheat, Mushroom, Pizza cutter */}
          <div className="mural-right mural-1" title="Wheat stalk outline">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.2" strokeLinecap="round" strokeLinejoin="round" style={{ width: "100%", height: "100%" }}>
              <path d="M12 22V8" />
              <path d="M12 8c-1.5-1.5-3-1-3-1s.5 2.5 3 3" />
              <path d="M12 8c1.5-1.5 3-1 3-1s-.5 2.5-3 3" />
              <path d="M12 12c-1.5-1.5-3-1-3-1s.5 2.5 3 3" />
              <path d="M12 12c1.5-1.5 3-1 3-1s-.5 2.5-3 3" />
              <path d="M12 16c-1.5-1.5-3-1-3-1s.5 2.5 3 3" />
              <path d="M12 16c1.5-1.5 3-1 3-1s-.5 2.5-3 3" />
            </svg>
          </div>
          <div className="mural-right mural-2" title="Mushroom outline">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.2" strokeLinecap="round" strokeLinejoin="round" style={{ width: "100%", height: "100%" }}>
              <path d="M5 12a7 7 0 0 1 14 0c0 1-1 2-3 2h-8c-2 0-3-1-3-2z" />
              <path d="M10 14v4a2 2 0 0 0 4 0v-4" />
            </svg>
          </div>
          <div className="mural-right mural-3" title="Pizza cutter outline">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.2" strokeLinecap="round" strokeLinejoin="round" style={{ width: "100%", height: "100%" }}>
              <circle cx="10" cy="10" r="7" />
              <path d="M15 15l6 6" />
              <path d="M18 14l3 3M14 18l3 3" />
            </svg>
          </div>
        </div>
        {children}
      </body>
    </html>
  );
}
