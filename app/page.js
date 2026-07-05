import OrderingFlow from "@/components/OrderingFlow";
import { fetchMenuItems } from "@/lib/menu";

export default async function HomePage() {
  const { data: menuItems, source } = await fetchMenuItems();

  return (
    <main id="main-content" className="page-shell">
      <section className="hero-card">
        <div>
          <p className="eyebrow">PizzaFlow</p>
          <h1>SliceMatic Full-Stack Ordering App</h1>
        </div>
        <div className="hero-links">
          <a href="/admin">Admin dashboard</a>
          <a href="/auth/login">Admin login</a>
        </div>
      </section>
      <OrderingFlow initialMenuItems={menuItems} menuSource={source} />
    </main>
  );
}
