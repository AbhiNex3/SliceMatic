"use client";

import { useState } from "react";
import { getSupabaseBrowserClient, isSupabaseConfigured } from "@/lib/supabase";

export default function LoginForm() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [message, setMessage] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    if (!isSupabaseConfigured()) {
      setMessage("Supabase environment variables are missing. Configure them before testing admin auth.");
      return;
    }

    const supabase = getSupabaseBrowserClient();
    setIsSubmitting(true);
    setMessage("");

    const { error } = await supabase.auth.signInWithPassword({ email, password });
    setIsSubmitting(false);

    if (error) {
      setMessage(error.message);
      return;
    }

    window.location.href = "/admin";
  }

  return (
    <section className="auth-card">
      <p className="eyebrow">Supabase Auth</p>
      <h1>Admin Login</h1>
      <p>
        Create an admin user in Supabase Auth, assign it the <strong>admin</strong> role in the <strong>profiles</strong>
        table, then use that account to access the dashboard.
      </p>
      <form onSubmit={handleSubmit}>
        <div className="field">
          <label>Email</label>
          <input type="email" value={email} onChange={(event) => setEmail(event.target.value)} placeholder="admin@slicematic.com" required />
        </div>
        <div className="field">
          <label>Password</label>
          <input type="password" value={password} onChange={(event) => setPassword(event.target.value)} placeholder="Enter password" required />
        </div>
        {message && <div className="banner error">{message}</div>}
        <div className="button-row">
          <button className="button" type="submit" disabled={isSubmitting}>
            {isSubmitting ? "Signing in..." : "Sign in"}
          </button>
          <a className="inline-link" href="/">Back to ordering flow</a>
        </div>
      </form>
    </section>
  );
}
