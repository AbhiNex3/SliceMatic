import { formatCurrency } from "@/lib/pricing";

export function filterOrders(orders, { paymentMode, startDate, endDate }) {
  return orders.filter((order) => {
    const createdAt = new Date(order.created_at);
    const paymentMatch = !paymentMode || paymentMode === "All" || order.payment_mode === paymentMode;
    const startMatch = !startDate || createdAt >= new Date(`${startDate}T00:00:00`);
    const endMatch = !endDate || createdAt <= new Date(`${endDate}T23:59:59`);
    return paymentMatch && startMatch && endMatch;
  });
}

export function buildDashboardMetrics(orders, lineItems) {
  const totalRevenue = orders.reduce((sum, order) => sum + Number(order.total || 0), 0);
  const hourCounts = new Map();
  const pizzaCounts = new Map();

  for (const order of orders) {
    const hour = new Date(order.created_at).getHours();
    hourCounts.set(hour, (hourCounts.get(hour) || 0) + 1);
  }

  for (const item of lineItems.filter((entry) => entry.category === "pizza")) {
    pizzaCounts.set(item.item_name, (pizzaCounts.get(item.item_name) || 0) + Number(item.quantity || 0));
  }

  const topSellingPizza = [...pizzaCounts.entries()].sort((a, b) => b[1] - a[1])[0];
  const busiestHour = [...hourCounts.entries()].sort((a, b) => b[1] - a[1])[0];

  return {
    orderCount: orders.length,
    totalRevenue,
    formattedRevenue: formatCurrency(totalRevenue),
    topSellingPizza: topSellingPizza ? `${topSellingPizza[0]} (${topSellingPizza[1]})` : "No orders yet",
    busiestHour: busiestHour ? `${String(busiestHour[0]).padStart(2, "0")}:00` : "No orders yet",
  };
}

export function buildCsv(orders) {
  const headers = [
    "id",
    "created_at",
    "customer_name",
    "phone",
    "quantity",
    "payment_mode",
    "subtotal",
    "discount",
    "gst",
    "total",
    "ai_recommendation",
  ];

  const rows = orders.map((order) => headers.map((header) => JSON.stringify(order[header] ?? "")).join(","));
  return [headers.join(","), ...rows].join("\n");
}
