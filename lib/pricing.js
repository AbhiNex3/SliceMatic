import { DISCOUNT_RATE, DISCOUNT_THRESHOLD, GST_RATE } from "@/lib/constants";

export function calculateBill({ base, pizza, toppings, quantity }) {
  const toppingTotal = toppings.reduce((sum, item) => sum + Number(item.price), 0);
  const unitPrice = Number(base.price) + Number(pizza.price) + toppingTotal;
  const subtotal = unitPrice * quantity;
  const discount = quantity >= DISCOUNT_THRESHOLD ? subtotal * DISCOUNT_RATE : 0;
  const taxableTotal = subtotal - discount;
  const gst = taxableTotal * GST_RATE;
  const total = taxableTotal + gst;

  return {
    unitPrice: Number(unitPrice.toFixed(2)),
    subtotal: Number(subtotal.toFixed(2)),
    discount: Number(discount.toFixed(2)),
    gst: Number(gst.toFixed(2)),
    total: Number(total.toFixed(2)),
  };
}

export function calculateCartBill(cartItems) {
  const subtotal = cartItems.reduce((sum, item) => sum + (Number(item.unitPrice) * Number(item.quantity)), 0);
  const totalQuantity = cartItems.reduce((sum, item) => sum + Number(item.quantity), 0);
  const discount = totalQuantity >= DISCOUNT_THRESHOLD ? subtotal * DISCOUNT_RATE : 0;
  const taxableTotal = subtotal - discount;
  const gst = taxableTotal * GST_RATE;
  const total = taxableTotal + gst;

  return {
    quantity: totalQuantity,
    subtotal: Number(subtotal.toFixed(2)),
    discount: Number(discount.toFixed(2)),
    gst: Number(gst.toFixed(2)),
    total: Number(total.toFixed(2)),
  };
}

export function formatCurrency(value) {
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 2,
    minimumFractionDigits: 2,
  }).format(Number(value || 0));
}
