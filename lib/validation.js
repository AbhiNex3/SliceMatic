import { MAX_NAME_LEN, MAX_QTY, MIN_NAME_LEN, MIN_QTY } from "@/lib/constants";

export function validateCustomerName(name) {
  const cleaned = (name || "").trim();
  if (!cleaned) throw new Error("Customer name cannot be empty or only spaces.");
  if (cleaned.length < MIN_NAME_LEN) throw new Error(`Customer name must be at least ${MIN_NAME_LEN} characters.`);
  if (cleaned.length > MAX_NAME_LEN) throw new Error(`Customer name must be at most ${MAX_NAME_LEN} characters.`);
  if (!/^[A-Za-z ]+$/.test(cleaned)) throw new Error("Customer name must contain alphabets and spaces only.");
  return cleaned.replace(/\s+/g, " ");
}

export function validatePhoneNumber(phone) {
  const cleaned = (phone || "").trim();
  if (!cleaned) throw new Error("Phone number cannot be empty.");
  if (cleaned.includes(" ")) throw new Error("Phone number cannot contain spaces.");
  if (!/^\d+$/.test(cleaned)) throw new Error("Phone number must contain digits only.");
  if (cleaned.length !== 10) throw new Error("Phone number must be exactly 10 digits.");
  if (!/^[6789]/.test(cleaned)) throw new Error("Phone number must start with 6, 7, 8, or 9.");
  return cleaned;
}

export function validateQuantity(value) {
  const cleaned = String(value ?? "").trim();
  if (!cleaned) throw new Error("Quantity cannot be blank.");
  if (cleaned.includes(".")) throw new Error("Quantity must be a whole number, not a decimal.");
  const qty = Number.parseInt(cleaned, 10);
  if (Number.isNaN(qty)) throw new Error("Quantity must be a whole number, not text.");
  if (qty < MIN_QTY) throw new Error(`Quantity must be at least ${MIN_QTY}.`);
  if (qty > MAX_QTY) throw new Error(`Quantity cannot exceed ${MAX_QTY} pizzas per order.`);
  return qty;
}

export function validateMenuIndex(value, maxValue, label, prices = []) {
  const cleaned = String(value ?? "").trim();
  if (!cleaned) throw new Error(`${label} selection cannot be empty.`);
  if (cleaned.includes(".")) throw new Error(`${label} selection must be a whole number index, not a decimal.`);
  const parsed = Number.parseInt(cleaned, 10);
  if (Number.isNaN(parsed)) throw new Error(`${label} selection must be an item number, not letters or text.`);
  if (parsed <= 0) throw new Error(`${label} selection must be positive and greater than 0.`);
  if (prices.includes(parsed)) throw new Error(`${label} selection looks like a price (₹${parsed}) instead of an item number.`);
  if (parsed > maxValue) throw new Error(`${label} selection ${parsed} is out of range. Maximum item number is ${maxValue}.`);
  return parsed;
}

export function validateToppingIndices(value, maxValue, prices = []) {
  const cleaned = String(value ?? "").trim();
  if (!cleaned) return [];
  const parts = cleaned.replace(/,/g, " ").split(/\s+/).filter(Boolean);
  const seen = new Set();
  return parts.map((part) => {
    const idx = validateMenuIndex(part, maxValue, "Topping", prices);
    if (seen.has(idx)) throw new Error(`Duplicate topping selection detected: ${idx}.`);
    seen.add(idx);
    return idx;
  });
}
