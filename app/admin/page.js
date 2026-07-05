import AdminDashboard from "@/components/AdminDashboard";

export const metadata = {
  title: "SliceMatic Admin Dashboard",
};

export default function AdminPage() {
  return (
    <main id="main-content" className="page-shell">
      <AdminDashboard />
    </main>
  );
}
