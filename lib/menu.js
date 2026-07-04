import { FALLBACK_MENU_ITEMS } from "@/lib/fallback-data";
import { getSupabaseServerAnonClient, isSupabaseConfigured } from "@/lib/supabase";

export function groupMenuItems(menuItems) {
  return {
    bases: menuItems.filter((item) => item.category === "base"),
    pizzas: menuItems.filter((item) => item.category === "pizza"),
    toppings: menuItems.filter((item) => item.category === "topping"),
  };
}

export async function fetchMenuItems() {
  if (!isSupabaseConfigured()) {
    return { data: FALLBACK_MENU_ITEMS, source: "fallback" };
  }

  const supabase = getSupabaseServerAnonClient();
  const { data, error } = await supabase
    .from("menu_items")
    .select("id, code, category, name, price, is_active")
    .eq("is_active", true)
    .order("code", { ascending: true });

  if (error || !data?.length) {
    return { data: FALLBACK_MENU_ITEMS, source: "fallback" };
  }

  return { data, source: "supabase" };
}
