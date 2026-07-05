"use client";

import { useEffect, useMemo, useState } from "react";
import { FALLBACK_RECOMMENDATION } from "@/lib/fallback-data";
import { calculateBill, calculateCartBill, formatCurrency } from "@/lib/pricing";
import { getSupabaseBrowserClient, isSupabaseConfigured } from "@/lib/supabase";
import {
  validateCustomerName,
  validateMenuIndex,
  validatePhoneNumber,
  validateQuantity,
  validateToppingIndices,
} from "@/lib/validation";

const steps = ["Customer", "Menu", "Bill", "Payment", "Done"];

function groupMenuItems(menuItems) {
  return {
    bases: menuItems.filter((item) => item.category === "base"),
    pizzas: menuItems.filter((item) => item.category === "pizza"),
    toppings: menuItems.filter((item) => item.category === "topping"),
  };
}

function getMockOrders() {
  if (typeof window === "undefined") return [];
  try {
    return JSON.parse(localStorage.getItem("slicematic_mock_orders") || "[]");
  } catch {
    return [];
  }
}

function saveMockOrder(order) {
  const current = getMockOrders();
  localStorage.setItem("slicematic_mock_orders", JSON.stringify([order, ...current]));
}

const PizzaCarousel = () => {
  const [activeIndex, setActiveIndex] = useState(0);
  const images = [
    { src: "/images/pizza1.png", title: "Signature Margherita", desc: "Fresh mozzarella, tomato, and sweet basil leaves." },
    { src: "/images/pizza2.png", title: "Chicago Deep Dish", desc: "Decadent cheese layer with rich pepperoni tomato sauce." },
    { src: "/images/pizza3.png", title: "Greek Mediterranean", desc: "Feta, olives, cherry tomatoes, and red onions." },
    { src: "/images/pizza4.png", title: "Classic Pepperoni", desc: "Crispy curled-edge pepperoni with bubbling cheese." },
    { src: "/images/pizza5.png", title: "Paneer Tikka Fusion", desc: "Tandoori-spiced paneer cubes with green peppers." }
  ];

  useEffect(() => {
    const interval = setInterval(() => {
      setActiveIndex((prev) => (prev + 1) % images.length);
    }, 4000);
    return () => clearInterval(interval);
  }, [images.length]);

  return (
    <div className="recommend-card" style={{ padding: 0, overflow: "hidden", position: "relative", height: "100%", minHeight: "360px", display: "flex", flexDirection: "column" }}>
      <div style={{ position: "relative", flex: 1, width: "100%", height: "100%" }}>
        {images.map((img, idx) => (
          <div
            key={idx}
            style={{
              position: "absolute",
              top: 0,
              left: 0,
              width: "100%",
              height: "100%",
              opacity: idx === activeIndex ? 1 : 0,
              transition: "opacity 0.8s ease-in-out",
              backgroundImage: `url(${img.src})`,
              backgroundSize: "cover",
              backgroundPosition: "center"
            }}
          />
        ))}
        
        <div style={{
          position: "absolute",
          bottom: 0,
          left: 0,
          right: 0,
          background: "linear-gradient(0deg, rgba(15,23,42,0.95) 0%, rgba(15,23,42,0.4) 60%, rgba(0,0,0,0) 100%)",
          padding: "20px 24px 30px",
          color: "#f8fafc"
        }}>
          <h4 style={{ margin: "0 0 6px 0", fontSize: "1.2rem", fontWeight: 700, color: "var(--accent)" }}>
            {images[activeIndex].title}
          </h4>
          <p style={{ margin: 0, fontSize: "0.9rem", color: "#cbd5e1" }}>
            {images[activeIndex].desc}
          </p>
        </div>
      </div>

      <button
        type="button"
        aria-label="Previous pizza slide"
        onClick={() => setActiveIndex((prev) => (prev - 1 + images.length) % images.length)}
        style={{
          position: "absolute",
          top: "50%",
          left: "12px",
          transform: "translateY(-50%)",
          background: "rgba(15, 23, 42, 0.6)",
          border: "1px solid rgba(255,255,255,0.1)",
          borderRadius: "50%",
          color: "#fff",
          width: "32px",
          height: "32px",
          cursor: "pointer",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          zIndex: 5
        }}
      >
        &lsaquo;
      </button>
      <button
        type="button"
        aria-label="Next pizza slide"
        onClick={() => setActiveIndex((prev) => (prev + 1) % images.length)}
        style={{
          position: "absolute",
          top: "50%",
          right: "12px",
          transform: "translateY(-50%)",
          background: "rgba(15, 23, 42, 0.6)",
          border: "1px solid rgba(255,255,255,0.1)",
          borderRadius: "50%",
          color: "#fff",
          width: "32px",
          height: "32px",
          cursor: "pointer",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          zIndex: 5
        }}
      >
        &rsaquo;
      </button>

      <div style={{
        position: "absolute",
        bottom: "12px",
        left: "50%",
        transform: "translateX(-50%)",
        display: "flex",
        gap: "8px",
        zIndex: 5
      }}>
        {images.map((_, idx) => (
          <button
            key={idx}
            type="button"
            aria-label={`Go to pizza slide ${idx + 1}`}
            onClick={() => setActiveIndex(idx)}
            style={{
              width: "8px",
              height: "8px",
              borderRadius: "50%",
              border: "none",
              background: idx === activeIndex ? "var(--accent)" : "rgba(255,255,255,0.3)",
              padding: 0,
              cursor: "pointer",
              transition: "background 0.3s"
            }}
          />
        ))}
      </div>

    </div>
  );
};

const OrderTracker = ({ step }) => {
  const [trackerStep, setTrackerStep] = useState(0);
  const trackerStates = [
    {
      title: "Preparing Pizza",
      desc: "Our chef is hand-tossing the dough and baking your pizza to perfection.",
      svg: (
        <svg viewBox="0 0 100 100" width="80" height="80" style={{ color: "var(--accent)" }}>
          <style>{`
            @keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
            @keyframes pulse { 0%, 100% { transform: scale(1); opacity: 0.6; } 50% { transform: scale(1.1); opacity: 1; } }
            .spin-elem { transform-origin: 50px 50px; animation: spin 8s linear infinite; }
            .pulse-elem { transform-origin: 50px 50px; animation: pulse 2s ease-in-out infinite; }
          `}</style>
          <circle cx="50" cy="50" r="40" stroke="currentColor" strokeWidth="2.5" fill="none" strokeDasharray="6, 4" className="spin-elem" />
          <path d="M50 50 L50 15 A35 35 0 0 1 80 32.5 Z" fill="rgba(245, 208, 97, 0.15)" stroke="currentColor" strokeWidth="2" className="pulse-elem" />
          <path d="M50 50 L50 85 A35 35 0 0 1 20 67.5 Z" fill="none" stroke="currentColor" strokeWidth="1.5" strokeDasharray="3, 3" />
          <circle cx="58" cy="30" r="3" fill="var(--accent)" />
          <circle cx="70" cy="40" r="2.5" fill="var(--accent)" />
        </svg>
      )
    },
    {
      title: "Packing Order",
      desc: "Carefully packing your fresh pizza into our thermal insulation box.",
      svg: (
        <svg viewBox="0 0 100 100" width="80" height="80" style={{ color: "var(--accent)" }}>
          <style>{`
            @keyframes boxLid { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-6px); } }
            .box-lid { animation: boxLid 2s ease-in-out infinite; }
          `}</style>
          <path d="M20 50 L50 65 L80 50 L80 80 L20 80 Z" stroke="currentColor" strokeWidth="2.5" fill="none" />
          <path d="M20 50 L50 35 L80 50 L50 62 Z" stroke="currentColor" strokeWidth="2.5" fill="rgba(245, 208, 97, 0.15)" className="box-lid" />
          <line x1="50" y1="65" x2="50" y2="80" stroke="currentColor" strokeWidth="2" />
        </svg>
      )
    },
    {
      title: "Executive Picking Up",
      desc: "The delivery partner has arrived at the store and is picking up the box.",
      svg: (
        <svg viewBox="0 0 100 100" width="80" height="80" style={{ color: "var(--accent)" }}>
          <style>{`
            @keyframes sway { 0%, 100% { transform: rotate(-4deg); } 50% { transform: rotate(4deg); } }
            .sway-item { transform-origin: 50px 70px; animation: sway 1.8s ease-in-out infinite; }
          `}</style>
          <circle cx="50" cy="25" r="8" stroke="currentColor" strokeWidth="2.5" fill="none" />
          <path d="M25 75 C25 55 35 45 50 45 C65 45 75 55 75 75" stroke="currentColor" strokeWidth="2.5" fill="none" />
          <g className="sway-item">
            <rect x="38" y="52" width="24" height="20" rx="3" fill="rgba(245, 208, 97, 0.15)" stroke="currentColor" strokeWidth="2.5" />
            <path d="M44 52 V46 C44 44 56 44 56 46 V52" stroke="currentColor" strokeWidth="2" fill="none" />
          </g>
        </svg>
      )
    },
    {
      title: "Delivery on the Way",
      desc: "Your delivery executive is driving towards your location with speed.",
      svg: (
        <svg viewBox="0 0 100 100" width="80" height="80" style={{ color: "var(--accent)" }}>
          <style>{`
            @keyframes drive { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-2px); } }
            @keyframes speedLine { 0% { stroke-dashoffset: 16; opacity: 0.3; } 50% { opacity: 1; } 100% { stroke-dashoffset: -16; opacity: 0.3; } }
            .scooter-body { animation: drive 1s ease-in-out infinite; }
            .line-fast { stroke-dasharray: 6, 6; animation: speedLine 0.8s linear infinite; }
          `}</style>
          <g className="scooter-body">
            <path d="M35 60 H65 L72 38 H60" stroke="currentColor" strokeWidth="2.5" fill="none" strokeLinecap="round" />
            <rect x="25" y="45" width="15" height="15" rx="2" fill="rgba(245, 208, 97, 0.15)" stroke="currentColor" strokeWidth="2" />
            <circle cx="38" cy="68" r="7" stroke="currentColor" strokeWidth="2" fill="none" />
            <circle cx="62" cy="68" r="7" stroke="currentColor" strokeWidth="2" fill="none" />
            <circle cx="54" cy="32" r="5" stroke="currentColor" strokeWidth="2" fill="none" />
            <path d="M46 55 L52 40 L60 46" stroke="currentColor" strokeWidth="2" fill="none" />
          </g>
          <line x1="5" y1="35" x2="22" y2="35" stroke="currentColor" strokeWidth="1.5" className="line-fast" />
          <line x1="10" y1="50" x2="24" y2="50" stroke="currentColor" strokeWidth="1.5" className="line-fast" />
        </svg>
      )
    }
  ];

  useEffect(() => {
    if (step !== 5) {
      setTrackerStep(0);
      return;
    }
    const timer = setInterval(() => {
      setTrackerStep((prev) => (prev < 3 ? prev + 1 : prev));
    }, 4500);
    return () => clearInterval(timer);
  }, [step]);

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "16px", margin: "20px 0", padding: "20px", background: "rgba(255, 255, 255, 0.02)", border: "1px solid var(--border)", borderRadius: "12px", textAlign: "left" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", borderBottom: "1px solid var(--border)", paddingBottom: "12px" }}>
        <h4 style={{ margin: 0, color: "var(--accent)", fontSize: "1.1rem" }}>Order Status Tracker</h4>
        <span className="badge ok" style={{ textTransform: "uppercase", fontSize: "10px", padding: "4px 8px" }}>Active</span>
      </div>

      <div style={{ display: "flex", justifyContent: "space-between", gap: "8px" }}>
        {trackerStates.map((state, idx) => {
          const isDone = idx < trackerStep;
          const isActive = idx === trackerStep;
          return (
            <div key={idx} style={{ flex: 1, textAlign: "center", opacity: isDone || isActive ? 1 : 0.35, transition: "opacity 0.3s" }}>
              <div style={{
                height: "6px",
                background: isDone ? "#22c55e" : isActive ? "var(--accent)" : "rgba(255,255,255,0.1)",
                borderRadius: "3px",
                marginBottom: "6px"
              }} />
              <span style={{ fontSize: "0.75rem", display: "block", color: isActive ? "var(--accent)" : "inherit" }}>
                {state.title}
              </span>
            </div>
          );
        })}
      </div>

      <div style={{ display: "flex", gap: "16px", alignItems: "center", flexWrap: "wrap", justifyContent: "center", marginTop: "8px" }}>
        <div style={{ width: "160px", height: "120px", overflow: "hidden", borderRadius: "8px", border: "1px solid var(--border)", background: "rgba(255, 255, 255, 0.02)", display: "flex", alignItems: "center", justifyContent: "center" }}>
          {trackerStates[trackerStep].svg}
        </div>

        <div style={{ flex: 1, minWidth: "200px" }}>
          <h4 style={{ margin: "0 0 4px 0", color: "var(--accent)" }}>
            {trackerStates[trackerStep].title}
          </h4>
          <p style={{ margin: 0, fontSize: "0.9rem", lineHeight: "1.4", color: "var(--muted)" }}>
            {trackerStates[trackerStep].desc}
          </p>
        </div>
      </div>
    </div>
  );
};

function Banner({ type, children }) {
  if (!children) return null;
  return <div className={`banner ${type}`}>{children}</div>;
}

function MenuTable({ title, items }) {
  let icon = null;
  if (title === "Bases") {
    icon = (
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" style={{ marginRight: 8, verticalAlign: "middle", color: "var(--accent)" }}>
        <path d="M12 22V8" />
        <path d="M12 8c-1.5-1.5-3-1-3-1s.5 2.5 3 3" />
        <path d="M12 8c1.5-1.5 3-1 3-1s-.5 2.5-3 3" />
      </svg>
    );
  } else if (title === "Pizzas") {
    icon = (
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" style={{ marginRight: 8, verticalAlign: "middle", color: "var(--accent)" }}>
        <path d="M12 21L3 6.5C3.5 5.5 5 4.5 7.5 4.5C10 4.5 12 5 12 5C12 5 14 4.5 16.5 4.5C19 4.5 20.5 5.5 21 6.5L12 21Z" />
        <path d="M4 7.5C7.5 6.5 12 7 12 7C12 7 16.5 6.5 20 7.5" />
      </svg>
    );
  } else if (title === "Toppings") {
    icon = (
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" style={{ marginRight: 8, verticalAlign: "middle", color: "var(--accent)" }}>
        <path d="M5 12a7 7 0 0 1 14 0c0 1-1 2-3 2h-8c-2 0-3-1-3-2z" />
        <path d="M10 14v4a2 2 0 0 0 4 0v-4" />
      </svg>
    );
  }

  return (
    <article className="menu-card">
      <h3 style={{ display: "flex", alignItems: "center" }}>{icon}{title}</h3>
      <table>
        <thead>
          <tr>
            <th>No.</th>
            <th>Item</th>
            <th>Price</th>
          </tr>
        </thead>
        <tbody>
          {items.map((item, index) => (
            <tr key={item.code}>
              <td>{index + 1}</td>
              <td>
                {item.name} <span className="muted">({item.code})</span>
              </td>
              <td>{formatCurrency(item.price)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </article>
  );
}

export default function OrderingFlow({ initialMenuItems, menuSource }) {
  const [step, setStep] = useState(1);
  const [feedback, setFeedback] = useState({ type: "info", message: "" });
  const [customer, setCustomer] = useState({ name: "", phone: "" });
  const [selection, setSelection] = useState({ baseIndex: "", pizzaIndex: "", toppingText: "", quantity: "" });
  const [recommendation, setRecommendation] = useState(null);
  const [isFetchingRecommendation, setIsFetchingRecommendation] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [savedOrderId, setSavedOrderId] = useState("");
  const [draft, setDraft] = useState(null);
  const [cart, setCart] = useState([]);
  const [paymentMode, setPaymentMode] = useState("Cash");
  const [errors, setErrors] = useState({});
  const [menuItems, setMenuItems] = useState(initialMenuItems);
  const [isRefreshingMenu, setIsRefreshingMenu] = useState(false);
  const [cardDetails, setCardDetails] = useState({ name: "", number: "", expiry: "", cvv: "" });
  const [cardErrors, setCardErrors] = useState({});
  const [cardSuccessMsg, setCardSuccessMsg] = useState("");
  const [sessionId, setSessionId] = useState("");

  useEffect(() => {
    let sId = sessionStorage.getItem("slicematic_funnel_session_id");
    if (!sId) {
      sId = typeof window !== "undefined" && window.crypto && window.crypto.randomUUID ? window.crypto.randomUUID() : Math.random().toString(36).substring(2, 15);
      sessionStorage.setItem("slicematic_funnel_session_id", sId);
    }
    setSessionId(sId);
  }, []);

  useEffect(() => {
    if (!sessionId) return;
    const stepName = steps[step - 1] || `Step ${step}`;
    logValidationEvent("funnel_step", JSON.stringify({ sessionId, stepName }));
  }, [step, sessionId]);

  const menu = useMemo(() => groupMenuItems(menuItems), [menuItems]);

  const sourceLabel = menuSource === "supabase" ? "Menu loaded Successfully" : "Fallback demo data loaded. Configure database settings.";

  async function logValidationEvent(eventType, message) {
    try {
      let loggedToSupabase = false;
      if (isSupabaseConfigured()) {
        const supabase = getSupabaseBrowserClient();
        const { error } = await supabase.from("validation_logs").insert({ event_type: eventType, message });
        if (!error) {
          loggedToSupabase = true;
        } else {
          console.warn("validation_logs table insert failed, falling back to localStorage:", error.message);
        }
      }
      
      if (!loggedToSupabase) {
        const currentLogs = JSON.parse(localStorage.getItem("slicematic_validation_logs") || "[]");
        const newLog = {
          id: window.crypto.randomUUID(),
          event_type: eventType,
          message,
          created_at: new Date().toISOString()
        };
        localStorage.setItem("slicematic_validation_logs", JSON.stringify([newLog, ...currentLogs]));
      }
    } catch (err) {
      console.error("Failed to log validation event:", err);
    }
  }

  async function handleRefreshMenu() {
    setIsRefreshingMenu(true);
    setFeedback({ type: "info", message: "Refreshing menu..." });
    try {
      if (!isSupabaseConfigured()) {
        setMenuItems(initialMenuItems);
        setFeedback({ type: "success", message: "Menu refreshed (local fallback data)." });
        return;
      }
      const supabase = getSupabaseBrowserClient();
      const { data, error } = await supabase
        .from("menu_items")
        .select("id, code, category, name, price, is_active")
        .eq("is_active", true)
        .order("code", { ascending: true });

      if (error) throw error;
      if (!data || data.length === 0) {
        throw new Error("No menu items found in database.");
      }
      setMenuItems(data);
      setFeedback({ type: "success", message: "Menu refreshed successfully!" });
    } catch (err) {
      setFeedback({ type: "error", message: `Failed to refresh menu: ${err.message}` });
    } finally {
      setIsRefreshingMenu(false);
    }
  }

  function handleSaveCardDetails() {
    const errs = {};
    setCardSuccessMsg("");

    if (!cardDetails.name.trim()) {
      errs.name = "Cardholder name is required";
    } else if (!/^[a-zA-Z\s]+$/.test(cardDetails.name)) {
      errs.name = "Cardholder name can contain letters only";
    }

    if (!/^\d{16}$/.test(cardDetails.number.replace(/\s+/g, ""))) {
      errs.number = "Please enter a valid 16-digit card number";
    }

    if (!/^(0[1-9]|1[0-2])\/([0-9]{2})$/.test(cardDetails.expiry)) {
      errs.expiry = "Expiry must be in MM/YY format";
    } else {
      const [m, y] = cardDetails.expiry.split("/");
      const expMonth = parseInt(m, 10);
      const expYear = parseInt("20" + y, 10);
      const now = new Date();
      const currentMonth = now.getMonth() + 1;
      const currentYear = now.getFullYear();
      if (expYear < currentYear || (expYear === currentYear && expMonth < currentMonth)) {
        errs.expiry = "Card has expired";
      }
    }

    if (!/^\d{3}$/.test(cardDetails.cvv)) {
      errs.cvv = "CVV must be 3 digits";
    }

    if (Object.keys(errs).length > 0) {
      setCardErrors(errs);
    } else {
      setCardErrors({});
      setCardSuccessMsg("Card details saved successfully!");
    }
  }

  async function handleCustomerContinue() {
    try {
      const name = validateCustomerName(customer.name);
      const phone = validatePhoneNumber(customer.phone);
      setCustomer({ name, phone });
      setFeedback({ type: "info", message: "Customer details look good. Generating the AI suggestion..." });
      setIsFetchingRecommendation(true);

      const response = await fetch("/api/recommend", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name, phone }),
      });
      const payload = await response.json().catch(() => null);
      setRecommendation(payload?.recommendation || FALLBACK_RECOMMENDATION);
      setStep(2);
      
      // Removed the front end success validation message, instead we log it to validation_logs and reset feedback state.
      setFeedback({ type: "info", message: "" });
      await logValidationEvent("customer_intake", `Customer details accepted. Review the AI suggestion, then continue with menu item numbers. (Name: ${name}, Phone: ${phone})`);
    } catch (error) {
      setFeedback({ type: "error", message: error.message });
    } finally {
      setIsFetchingRecommendation(false);
    }
  }

  function handleAddToCart() {
    try {
      setErrors({});
      const pizzaEntries = String(selection.pizzaIndex).replace(/,/g, " ").split(/\s+/).filter(Boolean);
      if (pizzaEntries.length > 1) {
        setErrors((prev) => ({ ...prev, pizzaIndex: "Please select only 1 pizza at a time" }));
        return;
      }

      const baseIndex = validateMenuIndex(selection.baseIndex, menu.bases.length, "Base", menu.bases.map((item) => Number(item.price)));
      const pizzaIndex = validateMenuIndex(selection.pizzaIndex, menu.pizzas.length, "Pizza", menu.pizzas.map((item) => Number(item.price)));
      const toppingIndices = validateToppingIndices(selection.toppingText, menu.toppings.length, menu.toppings.map((item) => Number(item.price)));
      const quantity = validateQuantity(selection.quantity);

      const base = menu.bases[baseIndex - 1];
      const pizza = menu.pizzas[pizzaIndex - 1];
      const toppings = toppingIndices.map((idx) => menu.toppings[idx - 1]);

      const currentCartQty = cart.reduce((sum, item) => sum + item.quantity, 0);
      if (currentCartQty + quantity > 10) {
        throw new Error(`Total order quantity cannot exceed 10 pizzas. You already have ${currentCartQty} in cart.`);
      }

      const item = {
        id: window.crypto.randomUUID(),
        base,
        pizza,
        toppings,
        quantity,
        unitPrice: Number(base.price) + Number(pizza.price) + toppings.reduce((sum, t) => sum + Number(t.price), 0),
      };

      setCart((prev) => [...prev, item]);
      setSelection({ baseIndex: "", pizzaIndex: "", toppingText: "", quantity: "" });
      setFeedback({ type: "success", message: `Added ${pizza.name} pizza to cart!` });
    } catch (error) {
      setFeedback({ type: "error", message: error.message });
    }
  }

  function handleRemoveFromCart(id) {
    setCart((prev) => {
      const next = prev.filter((item) => item.id !== id);
      if (next.length === 0) {
        setFeedback({ type: "info", message: "Cart is empty." });
      } else {
        setFeedback({ type: "info", message: "Item removed from cart." });
      }
      return next;
    });
  }

  function handleReviewBill() {
    setErrors({});
    let currentCart = [...cart];
    if (selection.baseIndex || selection.pizzaIndex || selection.quantity) {
      try {
        const pizzaEntries = String(selection.pizzaIndex).replace(/,/g, " ").split(/\s+/).filter(Boolean);
        if (pizzaEntries.length > 1) {
          setErrors((prev) => ({ ...prev, pizzaIndex: "Please select only 1 pizza at a time" }));
          return;
        }

        const baseIndex = validateMenuIndex(selection.baseIndex, menu.bases.length, "Base", menu.bases.map((item) => Number(item.price)));
        const pizzaIndex = validateMenuIndex(selection.pizzaIndex, menu.pizzas.length, "Pizza", menu.pizzas.map((item) => Number(item.price)));
        const toppingIndices = validateToppingIndices(selection.toppingText, menu.toppings.length, menu.toppings.map((item) => Number(item.price)));
        const quantity = validateQuantity(selection.quantity);

        const base = menu.bases[baseIndex - 1];
        const pizza = menu.pizzas[pizzaIndex - 1];
        const toppings = toppingIndices.map((idx) => menu.toppings[idx - 1]);

        const currentCartQty = currentCart.reduce((sum, item) => sum + item.quantity, 0);
        if (currentCartQty + quantity > 10) {
          throw new Error(`Total order quantity cannot exceed 10 pizzas. You already have ${currentCartQty} in cart.`);
        }

        const item = {
          id: window.crypto.randomUUID(),
          base,
          pizza,
          toppings,
          quantity,
          unitPrice: Number(base.price) + Number(pizza.price) + toppings.reduce((sum, t) => sum + Number(t.price), 0),
        };
        currentCart.push(item);
        setCart(currentCart);
        setSelection({ baseIndex: "", pizzaIndex: "", toppingText: "", quantity: "" });
      } catch (error) {
        setFeedback({ type: "error", message: error.message });
        return;
      }
    }

    if (currentCart.length === 0) {
      setFeedback({ type: "error", message: "Please select at least one pizza to add to your cart." });
      return;
    }

    const bill = calculateCartBill(currentCart);
    setDraft({ bill });
    setStep(3);
    setFeedback({ type: "success", message: "Review the itemised bill for all items in your cart." });
  }

  async function handleSubmitOrder() {
    if (!draft) return;
    if (!["Cash", "Card", "UPI"].includes(paymentMode)) {
      setFeedback({ type: "error", message: "Please select a valid payment mode: Cash, Card, or UPI." });
      return;
    }

    setIsSubmitting(true);
    try {
      const orderPayload = {
        customer_name: customer.name,
        phone: customer.phone,
        quantity: draft.bill.quantity,
        subtotal: draft.bill.subtotal,
        discount: draft.bill.discount,
        gst: draft.bill.gst,
        total: draft.bill.total,
        payment_mode: paymentMode,
        ai_recommendation: recommendation?.message || null,
      };

      const lineItemsPayload = [];
      cart.forEach((cartItem) => {
        lineItemsPayload.push({
          category: "base",
          menu_item_id: cartItem.base.id || null,
          item_code: cartItem.base.code,
          item_name: cartItem.base.name,
          unit_price: cartItem.base.price,
          quantity: cartItem.quantity,
        });
        lineItemsPayload.push({
          category: "pizza",
          menu_item_id: cartItem.pizza.id || null,
          item_code: cartItem.pizza.code,
          item_name: cartItem.pizza.name,
          unit_price: cartItem.pizza.price,
          quantity: cartItem.quantity,
        });
        cartItem.toppings.forEach((topping) => {
          lineItemsPayload.push({
            category: "topping",
            menu_item_id: topping.id || null,
            item_code: topping.code,
            item_name: topping.name,
            unit_price: topping.price,
            quantity: cartItem.quantity,
          });
        });
      });

      if (isSupabaseConfigured()) {
        const supabase = getSupabaseBrowserClient();
        const orderId = window.crypto.randomUUID();
        const { error: orderError } = await supabase
          .from("orders")
          .insert({ id: orderId, ...orderPayload });

        if (orderError) throw new Error(orderError.message);

        const { error: lineError } = await supabase.from("order_line_items").insert(
          lineItemsPayload.map((item) => ({ ...item, order_id: orderId }))
        );

        if (lineError) throw new Error(lineError.message);
        setSavedOrderId(orderId);
      } else {
        const mockId = `mock-${Date.now()}`;
        saveMockOrder({
          id: mockId,
          created_at: new Date().toISOString(),
          ...orderPayload,
          line_items: lineItemsPayload,
        });
        setSavedOrderId(mockId);
      }

      setStep(5);
      setFeedback({
        type: "success",
        message: "Order saved successfully. This fulfills the Stage 2 business rules while using the Stage 3 full-stack structure.",
      });
    } catch (error) {
      setFeedback({ type: "error", message: error.message || "Failed to submit order." });
    } finally {
      setIsSubmitting(false);
    }
  }

  function resetFlow() {
    setStep(1);
    setCustomer({ name: "", phone: "" });
    setSelection({ baseIndex: "", pizzaIndex: "", toppingText: "", quantity: "" });
    setRecommendation(null);
    setDraft(null);
    setCart([]);
    setPaymentMode("Cash");
    setSavedOrderId("");
    setFeedback({ type: "info", message: "Ready for a new order." });
  }

  return (
    <section className="panel">
      <div className="section-heading">
        <div>
          <h2>Customer Ordering Flow</h2>
          <p>Welcome → Customer details → AI suggestion → Menu item numbers → Bill → Payment → Confirmation</p>
        </div>
        <div style={{ display: "flex", gap: "10px", alignItems: "center" }}>
          <span className={`badge ${menuSource === "supabase" ? "ok" : "warn"}`}>{sourceLabel}</span>
          <button className="button-secondary" style={{ padding: "6px 12px", fontSize: "12px", margin: 0 }} onClick={handleRefreshMenu} disabled={isRefreshingMenu}>
            {isRefreshingMenu ? "Refreshing..." : "Refresh Menu"}
          </button>
        </div>
      </div>

      <div className="progress-row">
        {steps.map((label, index) => {
          const itemStep = index + 1;
          const status = itemStep === step ? "active" : itemStep < step ? "done" : "idle";
          return (
            <span key={label} className={`progress-chip ${status}`}>
              {itemStep}. {label}
            </span>
          );
        })}
      </div>

      <Banner type={feedback.type}>{feedback.message}</Banner>

      {step === 1 && (
        <div className="grid-two">
          <div className="summary-card">
            <h3>Step 1 · Customer intake</h3>
            <div className="field">
              <label htmlFor="customer-name">Name</label>
              <input id="customer-name" value={customer.name} onChange={(e) => setCustomer((prev) => ({ ...prev, name: e.target.value }))} placeholder="Alphabets and spaces only" />
              <small>Must be 2–40 characters. Spaces-only input is rejected.</small>
            </div>
            <div className="field">
              <label htmlFor="customer-phone">Phone number</label>
              <input id="customer-phone" value={customer.phone} onChange={(e) => setCustomer((prev) => ({ ...prev, phone: e.target.value }))} placeholder="10-digit Indian mobile number" />
              <small>Must start with 6, 7, 8, or 9.</small>
            </div>

            <div className="button-row">
              <button className="button" onClick={handleCustomerContinue} disabled={isFetchingRecommendation}>
                {isFetchingRecommendation ? "Generating suggestion..." : "Continue to menu"}
              </button>
            </div>
          </div>
          <PizzaCarousel />
        </div>
      )}

      {step >= 2 && (
        <>
          {recommendation && (
            <div className="recommend-card">
              <h3>{recommendation.title || "AI recommendation"}</h3>
              <p>{recommendation.message}</p>
            </div>
          )}

          {step === 2 && (
            <>
              <div className="menu-grid">
                <MenuTable title="Bases" items={menu.bases} />
                <MenuTable title="Pizzas" items={menu.pizzas} />
                <MenuTable title="Toppings" items={menu.toppings} />
              </div>

              <div className="grid-two">
                <div className="field">
                  <label htmlFor="base-index" style={{ display: "flex", alignItems: "center", gap: "6px" }}>
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={{ color: "var(--accent)" }}>
                      <path d="M12 22V8" /><path d="M12 8c-1.5-1.5-3-1-3-1s.5 2.5 3 3" /><path d="M12 8c1.5-1.5 3-1 3-1s-.5 2.5-3 3" />
                    </svg>
                    Base item number
                  </label>
                  <input id="base-index" value={selection.baseIndex} onChange={(e) => setSelection((prev) => ({ ...prev, baseIndex: e.target.value }))} placeholder="Example: 1" />
                </div>
                <div className="field">
                  <label htmlFor="pizza-index" style={{ display: "flex", alignItems: "center", gap: "6px" }}>
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={{ color: "var(--accent)" }}>
                      <path d="M12 21L3 6.5C3.5 5.5 5 4.5 7.5 4.5C10 4.5 12 5 12 5C12 5 14 4.5 16.5 4.5C19 4.5 20.5 5.5 21 6.5L12 21Z" /><path d="M4 7.5C7.5 6.5 12 7 12 7C12 7 16.5 6.5 20 7.5" />
                    </svg>
                    Pizza item number
                  </label>
                  <input id="pizza-index" value={selection.pizzaIndex} onChange={(e) => {
                    setSelection((prev) => ({ ...prev, pizzaIndex: e.target.value }));
                    setErrors((prev) => ({ ...prev, pizzaIndex: null }));
                  }} placeholder="Example: 3" />
                  {errors.pizzaIndex && <span className="field-error" style={{ color: "lightyellow", fontSize: "12px", marginTop: "4px", display: "block" }}>{errors.pizzaIndex}</span>}
                </div>
                <div className="field">
                  <label htmlFor="topping-text" style={{ display: "flex", alignItems: "center", gap: "6px" }}>
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={{ color: "var(--accent)" }}>
                      <path d="M5 12a7 7 0 0 1 14 0c0 1-1 2-3 2h-8c-2 0-3-1-3-2z" /><path d="M10 14v4a2 2 0 0 0 4 0v-4" />
                    </svg>
                    Topping item numbers
                  </label>
                  <input id="topping-text" value={selection.toppingText} onChange={(e) => setSelection((prev) => ({ ...prev, toppingText: e.target.value }))} placeholder="Optional. Example: 1, 4, 5" />
                </div>
                <div className="field">
                  <label htmlFor="quantity" style={{ display: "flex", alignItems: "center", gap: "6px" }}>
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={{ color: "var(--accent)" }}>
                      <rect x="3" y="3" width="18" height="18" rx="2" /><path d="M9 3v18M15 3v18M3 9h18M3 15h18" />
                    </svg>
                    Quantity
                  </label>
                  <input id="quantity" value={selection.quantity} onChange={(e) => setSelection((prev) => ({ ...prev, quantity: e.target.value }))} placeholder="1 to 10" />
                </div>
              </div>


              <div className="button-row" style={{ marginBottom: 20 }}>
                <button className="button-secondary" onClick={handleAddToCart}>Add to cart</button>
              </div>

              {cart.length > 0 && (
                <div className="summary-card" style={{ marginBottom: 20 }}>
                  <h3>Shopping Cart ({cart.reduce((sum, item) => sum + item.quantity, 0)} pizzas)</h3>
                  <table className="bill-table">
                    <thead>
                      <tr>
                        <th>Pizza Item</th>
                        <th>Base</th>
                        <th>Toppings</th>
                        <th>Qty</th>
                        <th>Price/Unit</th>
                        <th>Action</th>
                      </tr>
                    </thead>
                    <tbody>
                      {cart.map((item) => (
                        <tr key={item.id}>
                          <td>{item.pizza.name}</td>
                          <td>{item.base.name}</td>
                          <td>{item.toppings.length ? item.toppings.map(t => t.name).join(", ") : "No toppings"}</td>
                          <td>{item.quantity}</td>
                          <td>{formatCurrency(item.unitPrice)}</td>
                          <td>
                            <button className="button-danger" style={{ padding: "4px 8px", fontSize: "12px" }} onClick={() => handleRemoveFromCart(item.id)}>Remove</button>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}

              <div className="button-row">
                <button className="button-secondary" onClick={() => setStep(1)}>Back</button>
                <button className="button" onClick={handleReviewBill} disabled={cart.length === 0 && !selection.baseIndex && !selection.pizzaIndex}>
                  Review bill
                </button>
              </div>
            </>
          )}
        </>
      )}

      {step === 3 && draft && (
        <div className="summary-card">
          <h3>Step 3 · Itemised bill</h3>
          <div className="summary-meta">
            <span><strong>Customer:</strong> {customer.name}</span>
            <span><strong>Phone:</strong> {customer.phone}</span>
            <span><strong>Total Quantity:</strong> {draft.bill.quantity}</span>
            <span><strong>Payment modes:</strong> Cash / Card / UPI</span>
          </div>
          <table className="bill-table">
            <thead>
              <tr>
                <th>
                  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={{ marginRight: 6, verticalAlign: "middle", color: "var(--accent)" }}>
                    <path d="M12 21L3 6.5C3.5 5.5 5 4.5 7.5 4.5C10 4.5 12 5 12 5C12 5 14 4.5 16.5 4.5C19 4.5 20.5 5.5 21 6.5L12 21Z" /><path d="M4 7.5C7.5 6.5 12 7 12 7C12 7 16.5 6.5 20 7.5" />
                  </svg>
                  Pizza
                </th>
                <th>
                  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={{ marginRight: 6, verticalAlign: "middle", color: "var(--accent)" }}>
                    <path d="M12 22V8" /><path d="M12 8c-1.5-1.5-3-1-3-1s.5 2.5 3 3" /><path d="M12 8c1.5-1.5 3-1 3-1s-.5 2.5-3 3" />
                  </svg>
                  Base
                </th>
                <th>
                  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={{ marginRight: 6, verticalAlign: "middle", color: "var(--accent)" }}>
                    <path d="M5 12a7 7 0 0 1 14 0c0 1-1 2-3 2h-8c-2 0-3-1-3-2z" /><path d="M10 14v4a2 2 0 0 0 4 0v-4" />
                  </svg>
                  Toppings
                </th>
                <th>Qty</th>
                <th>Subtotal</th>
              </tr>
            </thead>
            <tbody>
              {cart.map((item) => (
                <tr key={item.id}>
                  <td>
                    {item.pizza.name} <span className="muted">({formatCurrency(item.pizza.price)})</span>
                  </td>
                  <td>
                    {item.base.name} <span className="muted">({formatCurrency(item.base.price)})</span>
                  </td>
                  <td>
                    {item.toppings.length 
                      ? `${item.toppings.map(t => t.name).join(", ")} (${formatCurrency(item.toppings.reduce((sum, t) => sum + t.price, 0))})` 
                      : "No toppings"}
                  </td>
                  <td>{item.quantity}</td>
                  <td>{formatCurrency(item.unitPrice * item.quantity)}</td>
                </tr>
              ))}
              <tr>
                <td colSpan={4}>Subtotal</td>
                <td>{formatCurrency(draft.bill.subtotal)}</td>
              </tr>
              <tr>
                <td colSpan={4}>Bulk discount (10% for 5+ pizzas)</td>
                <td>- {formatCurrency(draft.bill.discount)}</td>
              </tr>
              <tr>
                <td colSpan={4}>GST @ 18% after discount</td>
                <td>{formatCurrency(draft.bill.gst)}</td>
              </tr>
              <tr className="total-row">
                <td colSpan={4}>Final payable</td>
                <td>{formatCurrency(draft.bill.total)}</td>
              </tr>
            </tbody>
          </table>
          <div className="button-row">
            <button className="button-secondary" onClick={() => setStep(2)}>Back to menu</button>
            <button className="button" onClick={() => setStep(4)}>Proceed to payment</button>
          </div>
        </div>
      )}

      {step === 4 && draft && (
        <div className="summary-card">
          <h3>Step 4 · Payment and persistence</h3>
          <div className="field">
            <label htmlFor="payment-mode">Payment mode</label>
            <select id="payment-mode" value={paymentMode} onChange={(e) => setPaymentMode(e.target.value)}>
              <option value="Cash">Cash</option>
              <option value="Card">Card</option>
              <option value="UPI">UPI</option>
            </select>
          </div>


          {paymentMode === "UPI" && (
            <div style={{ textAlign: "center", margin: "20px 0", padding: "16px", background: "rgba(255, 255, 255, 0.03)", border: "1px dashed var(--border)", borderRadius: "8px" }}>
              <p style={{ margin: "0 0 12px 0", fontSize: "0.95rem", color: "var(--accent)", fontWeight: "600" }}>Scan to Pay via UPI</p>
              <div style={{ display: "inline-block", background: "#fff", padding: "10px", borderRadius: "8px", boxShadow: "0 4px 12px rgba(0,0,0,0.1)" }}>
                <img 
                  src={`https://api.qrserver.com/v1/create-qr-code/?size=160x160&data=${encodeURIComponent(typeof window !== "undefined" ? window.location.origin + "/payment-success" : "http://localhost:3000/payment-success")}`}
                  alt="UPI Payment QR Code"
                  width="160"
                  height="160"
                  style={{ display: "block" }}
                />
              </div>
              <p className="muted" style={{ margin: "10px 0 0 0", fontSize: "0.8rem" }}>
                Scan the QR code above to navigate to the payment confirmation page.
              </p>
            </div>
          )}

          {paymentMode === "Cash" && (
            <div style={{ margin: "20px 0", padding: "16px", background: "rgba(255, 255, 255, 0.02)", border: "1px dashed var(--border)", borderRadius: "8px", textAlign: "center" }}>
              <p style={{ color: "var(--accent)", margin: 0, fontSize: "0.95rem", fontStyle: "italic" }}>
                "Please be ready with the exact change to help us serve you better"
              </p>
            </div>
          )}

          {paymentMode === "Card" && (
            <div style={{ margin: "20px 0", padding: "20px", background: "rgba(255, 255, 255, 0.02)", border: "1px solid var(--border)", borderRadius: "10px" }}>
              <h4 style={{ margin: "0 0 16px 0", fontSize: "1.1rem", color: "var(--accent)" }}>Credit/Debit Card Details</h4>
              
              <div className="field" style={{ marginBottom: "12px" }}>
                <label htmlFor="card-name">Cardholder Name</label>
                <input 
                  id="card-name"
                  type="text" 
                  value={cardDetails.name} 
                  onChange={(e) => setCardDetails(prev => ({ ...prev, name: e.target.value }))} 
                  placeholder="Enter name on card" 
                />
                {cardErrors.name && <small style={{ color: "lightyellow" }}>{cardErrors.name}</small>}
              </div>

              <div className="field" style={{ marginBottom: "12px" }}>
                <label htmlFor="card-number">Card Number (16 Digits)</label>
                <input 
                  id="card-number"
                  type="text" 
                  maxLength="16"
                  value={cardDetails.number} 
                  onChange={(e) => setCardDetails(prev => ({ ...prev, number: e.target.value.replace(/\D/g, "") }))} 
                  placeholder="1234567812345678" 
                />
                {cardErrors.number && <small style={{ color: "lightyellow" }}>{cardErrors.number}</small>}
              </div>

              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "12px", marginBottom: "16px" }}>
                <div className="field">
                  <label htmlFor="card-expiry">Expiry Date (MM/YY)</label>
                  <input 
                    id="card-expiry"
                    type="text" 
                    maxLength="5"
                    value={cardDetails.expiry} 
                    onChange={(e) => {
                      let val = e.target.value;
                      if (val.length === 2 && !val.includes("/")) val += "/";
                      setCardDetails(prev => ({ ...prev, expiry: val }));
                    }} 
                    placeholder="MM/YY" 
                  />
                  {cardErrors.expiry && <small style={{ color: "lightyellow" }}>{cardErrors.expiry}</small>}
                </div>
                <div className="field">
                  <label htmlFor="card-cvv">CVV (3 Digits)</label>
                  <input 
                    id="card-cvv"
                    type="password" 
                    maxLength="3"
                    value={cardDetails.cvv} 
                    onChange={(e) => setCardDetails(prev => ({ ...prev, cvv: e.target.value.replace(/\D/g, "") }))} 
                    placeholder="***" 
                  />
                  {cardErrors.cvv && <small style={{ color: "lightyellow" }}>{cardErrors.cvv}</small>}
                </div>
              </div>


              <button 
                type="button" 
                className="button-secondary" 
                style={{ width: "100%", padding: "10px", margin: "10px 0 0 0" }} 
                onClick={handleSaveCardDetails}
              >
                Save my details
              </button>

              {cardSuccessMsg && (
                <div className="card-success-msg" style={{ marginTop: "12px", color: "#22c55e", fontSize: "0.9rem", fontWeight: "600", textAlign: "center" }}>
                  {cardSuccessMsg}
                </div>
              )}
            </div>
          )}

          <p className="muted">
            Completed orders are saved to database tables ({"menu_items"}, {"orders"}, {"order_line_items"}).
            If the database is not configured locally, the app stores mock orders in browser localStorage so you can still demo the flow.
          </p>
          <div className="button-row">
            <button className="button-secondary" onClick={() => setStep(3)}>Back to bill</button>
            <button className="button" onClick={handleSubmitOrder} disabled={isSubmitting}>
              {isSubmitting ? "Saving order..." : "Confirm order"}
            </button>
          </div>
        </div>
      )}

      {step === 5 && draft && (
        <div className="confirm-card">
          <h2>✅ Order confirmed</h2>
          <OrderTracker step={step} />
          <p><strong>Order ID:</strong> {savedOrderId}</p>
          <p><strong>Customer:</strong> {customer.name}</p>
          <p><strong>Phone:</strong> {customer.phone}</p>
          <p><strong>Items:</strong></p>
          <ul style={{ paddingLeft: "20px", marginBottom: "15px" }}>
            {cart.map((item, idx) => (
              <li key={item.id || idx}>
                {item.pizza.name} on {item.base.name} base {item.toppings.length ? `with ${item.toppings.map(t => t.name).join(", ")}` : ""} (Qty: {item.quantity})
              </li>
            ))}
          </ul>
          <p><strong>Total Quantity:</strong> {draft.bill.quantity}</p>
          <p><strong>Payment mode:</strong> {paymentMode}</p>
          <p><strong>Amount:</strong> {formatCurrency(draft.bill.total)}</p>
          <p><strong>AI suggestion shown:</strong> {recommendation?.message || "No recommendation generated"}</p>
          <div className="button-row">
            <button className="button" onClick={resetFlow}>Place another order</button>
            <a className="inline-link" href="/admin">Open admin dashboard</a>
          </div>
        </div>
      )}
    </section>
  );
}
