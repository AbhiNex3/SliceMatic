import { FALLBACK_MENU_ITEMS, FALLBACK_RECOMMENDATION } from "@/lib/fallback-data";
import { OPENROUTER_DEFAULT_MODEL } from "@/lib/constants";
import { getSupabaseServiceClient, isServiceRoleConfigured, isSupabaseConfigured } from "@/lib/supabase";

function getFirstTimeRecommendation(menuItemsList) {
  const items = menuItemsList || FALLBACK_MENU_ITEMS;
  const pizzas = items.filter((item) => item.category === "pizza");
  const bases = items.filter((item) => item.category === "base");
  const toppings = items.filter((item) => item.category === "topping");

  const mostExpensivePizza = [...pizzas].sort((a, b) => b.price - a.price)[0] || { name: "BBQ Chicken" };
  const topToppings = [...toppings].sort((a, b) => b.price - a.price).slice(0, 3);
  const toppingNames = topToppings.map((t) => t.name).join(", ");
  const baseName = bases.find((b) => b.name === "Cheese Burst")?.name || bases[0]?.name || "Cheese Burst";

  return {
    title: "First-timer recommendation",
    message: `Welcome to SliceMatic! As a first-time customer, we recommend our premium ${mostExpensivePizza.name} on a ${baseName} base, topped with ${toppingNames} for the ultimate experience.`,
  };
}

function buildFallbackRecommendation(phone) {
  return getFirstTimeRecommendation(FALLBACK_MENU_ITEMS);
}

export async function POST(request) {
  const { name, phone } = await request.json();

  if (!phone || !name) {
    return Response.json({ recommendation: getFirstTimeRecommendation(FALLBACK_MENU_ITEMS) }, { status: 200 });
  }

  if (!isSupabaseConfigured() || !isServiceRoleConfigured()) {
    return Response.json({ recommendation: getFirstTimeRecommendation(FALLBACK_MENU_ITEMS), mode: "fallback" }, { status: 200 });
  }

  try {
    const supabase = getSupabaseServiceClient();

    // Fetch active menu items to calculate highest-priced items dynamically
    const { data: menuData } = await supabase
      .from("menu_items")
      .select("category, name, price")
      .eq("is_active", true);

    const activeMenu = menuData && menuData.length ? menuData : FALLBACK_MENU_ITEMS;

    // Check customer orders history
    const { data: orders, error } = await supabase
      .from("orders")
      .select("id, created_at, customer_name, phone, payment_mode, total")
      .eq("phone", phone)
      .order("created_at", { ascending: false })
      .limit(5);

    if (error) throw error;

    // First-time customer check: if no orders history, return the custom recommendation rule directly
    if (!orders || orders.length === 0) {
      return Response.json({ recommendation: getFirstTimeRecommendation(activeMenu), mode: "first-timer" }, { status: 200 });
    }

    const orderIds = orders.map((order) => order.id);
    let lineItems = [];

    const { data: lines, error: linesError } = await supabase
      .from("order_line_items")
      .select("order_id, category, item_name, quantity")
      .in("order_id", orderIds);
    if (linesError) throw linesError;
    lineItems = lines || [];

    const historySummary = orders.map((order) => {
      const items = lineItems
        .filter((line) => line.order_id === order.id)
        .map((line) => `${line.category}:${line.item_name} x${line.quantity}`)
        .join(", ");
      return `Order ${order.id}: total ₹${order.total}, payment ${order.payment_mode}, items [${items}]`;
    });

    const systemPrompt = [
      "You are SliceMatic's pizza recommendation assistant.",
      "Recommend exactly one pizza, one base, and up to two toppings.",
      "Use past order patterns when available.",
      "Answer in JSON with keys title and message.",
      "Keep the recommendation under 55 words and make it sound useful for the user.",
    ].join(" ");

    const userPrompt = [
      `Customer name: ${name}`,
      `Customer phone: ${phone}`,
      `Past order history: ${historySummary.join(" | ")}`,
      "Menu catalog includes bases Thin Crust, Thick Crust, Cheese Burst, Whole Wheat, Multigrain; pizzas Margherita, Chicago Deep Dish, Greek Mediterranean, California Veggie, Farm House, Pepperoni Classic, BBQ Chicken, Paneer Tikka; toppings Black Olives, Extra Cheese, Button Mushrooms, Green Peppers, Jalapenos, Sun-Dried Tomatoes, Caramelised Onions, Sweet Corn, Roasted Garlic, Peri-Peri Drizzle.",
    ].join("\n");

    if (!process.env.OPENROUTER_API_KEY) {
      return Response.json({ recommendation: getFirstTimeRecommendation(activeMenu), mode: "fallback" }, { status: 200 });
    }

    const llmResponse = await fetch("https://openrouter.ai/api/v1/chat/completions", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${process.env.OPENROUTER_API_KEY}`,
      },
      body: JSON.stringify({
        model: OPENROUTER_DEFAULT_MODEL,
        response_format: { type: "json_object" },
        messages: [
          { role: "system", content: systemPrompt },
          { role: "user", content: userPrompt },
        ],
      }),
    });

    const llmPayload = await llmResponse.json();
    const rawContent = llmPayload?.choices?.[0]?.message?.content;
    if (!rawContent) throw new Error("OpenRouter returned an empty response.");

    const recommendation = JSON.parse(rawContent);
    return Response.json({ recommendation, mode: "openrouter" }, { status: 200 });
  } catch (error) {
    return Response.json(
      { recommendation: getFirstTimeRecommendation(FALLBACK_MENU_ITEMS), mode: "fallback", error: error.message },
      { status: 200 }
    );
  }
}
