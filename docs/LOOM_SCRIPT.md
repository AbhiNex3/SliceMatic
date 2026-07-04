# Loom Video Script (3–5 Minutes)

## Goal
Show every Stage 3 feature clearly: customer ordering flow, AI recommendation, Supabase-backed persistence, admin dashboard, and submission readiness.

## Suggested Recording Outline

### 0:00–0:30 — Intro
- Introduce the team and the project name: SliceMatic.
- State that this is the Stage 3 full-stack rebuild of the Stage 2 MVP.
- Mention the stack: Next.js on Vercel, Supabase for DB/Auth, OpenRouter for AI recommendation.

### 0:30–1:45 — Customer Ordering Flow
- Open the homepage.
- Enter a valid customer name and phone number.
- Point out that an AI recommendation appears after customer intake.
- Show menu data loaded from Supabase.
- Enter base number, pizza number, topping numbers, and quantity.
- Review the bill and explicitly mention:
  - discount is 10% for quantity >= 5
  - GST is applied at 18% after discount
  - payment options are Cash, Card, and UPI
- Confirm the order.

### 1:45–2:45 — Validation and Edge Cases
- Quickly demonstrate one or two invalid cases:
  - blank name
  - invalid phone prefix
  - quantity 11
  - entering a price instead of an item number
- Show that the app responds with helpful validation messages and does not crash.

### 2:45–3:45 — Admin Dashboard
- Open the admin login page.
- Sign in with the admin account.
- Show:
  - order history table
  - filter by payment mode/date
  - total revenue
  - top-selling pizza
  - busiest hour
  - CSV export

### 3:45–4:30 — AI Feature Explanation
- Open the README section with the system prompt.
- Explain that the recommendation engine uses phone-number order history from Supabase.
- Mention the OpenRouter model selected and why.

### 4:30–5:00 — Wrap-up
- Mention deployment URLs that will be submitted.
- Point to the README, schema, seed SQL, and checklist.
- End with the public Vercel URL on screen.
