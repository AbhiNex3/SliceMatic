# Live 10-Minute Presentation Plan

## Team Speaking Order
1. **Member 1 — Product + architecture**
2. **Member 2 — Customer ordering flow**
3. **Member 3 — Supabase schema + admin dashboard**
4. **Member 4 — AI feature + demo Q&A prep**

## Slide / Talk Track Outline

### 1. Problem and goal (1 minute)
- SliceMatic needs a production-grade ordering system.
- Stage 3 upgrades the Stage 2 MVP into a live full-stack app.

### 2. Architecture overview (2 minutes)
- Next.js frontend on Vercel
- Supabase tables for menu, orders, line items
- Supabase Auth for admin access
- OpenRouter recommendation API
- Mention row-level security and why line items are separated from orders

### 3. Customer ordering flow (2 minutes)
- Customer intake validation
- AI recommendation step
- Menu selection by item numbers
- Bill review with discount and GST
- Payment + order confirmation

### 4. Admin dashboard (2 minutes)
- Login via Supabase Auth
- Filters by date and payment
- Revenue summary
- Top-selling pizza
- Busiest hour
- CSV export

### 5. AI feature (1 minute)
- Explain recommendation prompt
- Explain why the chosen OpenRouter model fits low-latency checkout UX
- Show how recommendation text is stored with the order

### 6. Q&A readiness (2 minutes)
Be ready to answer:
- Why use separate `orders` and `order_line_items` tables?
- How does RLS protect the dashboard?
- Where is the discount threshold defined?
- How would you change discount from 5 pizzas to 3?
- Which function validates menu item numbers?

## Live Change Demo
If the grader asks to change the discount threshold, open `lib/constants.js`, update `DISCOUNT_THRESHOLD`, save, restart, and show the result on a fresh order.
