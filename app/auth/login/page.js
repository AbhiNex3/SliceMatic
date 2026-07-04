import LoginForm from "@/components/LoginForm";

export const metadata = {
  title: "SliceMatic Admin Login",
};

export default function LoginPage() {
  return (
    <main className="page-shell narrow-shell">
      <LoginForm />
    </main>
  );
}
