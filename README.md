# SliceMatic — Full-Stack App + Live Demo

This repository upgrades the Stage 2 Gradio MVP into a Stage 3 full-stack submission aligned to the PizzaFlow brief: a Vercel-hosted customer ordering UI, Supabase-backed data model and admin dashboard, plus an OpenRouter-powered AI recommendation feature. The project preserves all Stage 2 business rules: name and phone validation, quantity limits, 10% discount for quantity `>= 5`, GST at 18% after discount, valid payment modes (`Cash`, `Card`, `UPI`), and an itemised order summary. [Source](https://www.genspark.ai/api/files/s/hSnyPnYr)

## Team
AbhiNex3
Ashwin-ap
jaidev12
Singhal-Akshat

## Stage 3 Requirements Covered

- **Frontend on Vercel:** implemented as a Next.js app with responsive ordering and admin pages.
- **Backend + Database on Supabase:** includes `menu_items`, `orders`, `order_line_items`, and `profiles` tables with row-level security policies.
- **Admin dashboard:** login via Supabase Auth, plus filters by date and payment mode, total revenue, top-selling pizza, busiest hour, and CSV export.
- **AI feature via OpenRouter:** Option A — recommendation engine based on the customer phone number and prior orders.
- **Stage 2 logic preserved:** all original validation, discount, GST, payment, and summary rules remain intact. [Source](https://www.genspark.ai/api/files/s/hSnyPnYr)

## Tech Stack

- **Framework:** Next.js 14 (App Router)
- **Frontend hosting:** Vercel
- **Database + Auth:** Supabase PostgreSQL + Supabase Auth
- **AI integration:** OpenRouter API using `openai/gpt-4.1-mini`
- **Language:** JavaScript

## Why `openai/gpt-4.1-mini` on OpenRouter

This model is a strong fit for the recommendation feature because it balances latency, cost, and instruction-following quality. The app only needs a short, structured recommendation in JSON, so a compact model is a better trade-off than a larger, slower model for real-time checkout UX.

## Repository Structure

```text
app/
  admin/page.js                # Admin dashboard route
  api/recommend/route.js       # OpenRouter recommendation endpoint
  auth/login/page.js           # Supabase Auth login
  globals.css                  # Shared UI styles
  layout.js                    # Root layout
  page.js                      # Ordering landing page
components/
  AdminDashboard.js            # Dashboard analytics and CSV export
  LoginForm.js                 # Admin sign-in
  OrderingFlow.js              # Step-by-step ordering flow
lib/
  analytics.js                 # Dashboard metrics and CSV builder
  constants.js                 # Discount, GST, payment constants
  fallback-data.js             # Local demo fallback data
  menu.js                      # Menu loading helpers
  pricing.js                   # Itemised bill calculation
  supabase.js                  # Supabase client helpers
  validation.js                # Stage 2 validation logic
supabase/
  schema.sql                   # Database schema and policies
  seed.sql                     # Seed menu and sample orders
.env.example                   # Environment variables template
SUBMISSION_CHECKLIST.md        # Final Stage 3 checklist
```

## Architecture Diagram

```mermaid
flowchart TD
    Customer[Customer Browser on Vercel] --> Frontend[Next.js Ordering UI]
    Frontend -->|public reads| Menu[(Supabase menu_items)]
    Frontend -->|public insert| Orders[(Supabase orders)]
    Frontend -->|public insert| Lines[(Supabase order_line_items)]
    Frontend -->|POST /api/recommend| API[Next.js API Route]
    API -->|service role query| History[(Supabase order history)]
    API -->|LLM prompt| OR[OpenRouter]
    Admin[Admin User] --> Login[Supabase Auth Login]
    Login --> Dashboard[Admin Dashboard]
    Dashboard -->|admin-select with RLS| Orders
    Dashboard -->|admin-select with RLS| Lines
    Dashboard -->|admin-select with RLS| Menu
```

## Database Design

The schema follows the Stage 3 requirement for separate tables for menu data, orders, and order line items. [Source](https://www.genspark.ai/api/files/s/hSnyPnYr)

### `menu_items`
Stores bases, pizzas, and toppings in a unified menu table with `category`, `code`, `name`, and `price`. The customer UI reads from this table instead of local `.txt` files.

### `orders`
Stores one row per completed order with customer details, quantity, subtotal, discount, GST, total, payment mode, AI recommendation text, and creation timestamp.

### `order_line_items`
Stores the detailed composition of each order. Each base, pizza, and topping is written as its own row, which makes analytics easier for top-selling pizza, category-level reporting, and auditability.

### `profiles`
Stores admin role metadata keyed to `auth.users.id`. The row-level security policies use this table to determine who can view orders and order line items.

## Setup Instructions

### 1. Install dependencies

```bash
npm install
```

### 2. Configure environment variables

Copy `.env.example` to `.env.local` and fill in the values:

```bash
cp .env.example .env.local
```

Required values:

- `NEXT_PUBLIC_SUPABASE_URL`
- `NEXT_PUBLIC_SUPABASE_ANON_KEY`
- `SUPABASE_SERVICE_ROLE_KEY`
- `OPENROUTER_API_KEY`
- `OPENROUTER_MODEL` (optional, defaults to `openai/gpt-4.1-mini`)

### 3. Set up Supabase

1. Create a new Supabase project.
2. Open the SQL editor and run `supabase/schema.sql`.
3. Run `supabase/seed.sql`.
4. In Supabase Auth, create an admin user.
5. Insert a matching row in `public.profiles` with role = `admin`.

Example:

```sql
insert into public.profiles (id, email, role)
values ('YOUR_AUTH_USER_UUID', 'admin@slicematic.com', 'admin');
```

### 4. Run locally

```bash
npm run dev
```

Open `http://localhost:3000`.

## Deployment to Vercel

1. Push this repository to GitHub.
2. Import the repository into Vercel.
3. Add the same environment variables in the Vercel project settings.
4. Deploy.
5. Verify the public URL works end-to-end for customer ordering and admin login.

## AI Feature Description

The implemented AI feature is **Option A — Recommendation Engine**. After the customer enters name and phone number, the app:

1. looks up recent orders for that phone number in Supabase,
2. summarizes the order history,
3. sends the history plus the current menu catalog to OpenRouter,
4. receives a short personalized recommendation in JSON,
5. shows that recommendation before menu selection begins.

If OpenRouter or the Supabase service-role environment variable is missing, the app returns a deterministic fallback recommendation so the flow remains demoable.

## System Prompt Used for OpenRouter

```text
You are SliceMatic's pizza recommendation assistant.
Recommend exactly one pizza, one base, and up to two toppings.
Use past order patterns when available.
Answer in JSON with keys title and message.
Keep the recommendation under 55 words and make it sound useful for the user.
```

## Expected User Flow

1. Customer lands on the ordering page.
2. Customer enters name and phone number.
3. AI recommendation appears based on past orders or fallback logic.
4. Customer selects base number, pizza number, optional topping numbers, and quantity.
5. App validates all fields using the Stage 2 rules.
6. App shows an itemised bill with subtotal, discount, GST, and total.
7. Customer selects payment mode.
8. App writes the order to Supabase.
9. Admin logs in separately to inspect orders and dashboard analytics.

## Manual Test Cases

These are the same Stage 2 edge cases and should still be demonstrated in Stage 3: [Source](https://www.genspark.ai/api/files/s/hSnyPnYr)

- blank or spaces-only customer name
- phone number starting with `1`
- quantity `0` or `11`
- menu item number `0` or out of range
- entering a menu price instead of an item number
- empty input
- non-integer quantity such as `2.5` or `three`
- menu/data issues (for Stage 3, malformed records should be prevented at seed/schema level)

## Live Demo Notes

During the class demo, the graders may ask for a live change such as modifying the discount threshold from 5 pizzas to 3. To do that quickly, edit:

```text
lib/constants.js
```

Change:

```js
export const DISCOUNT_THRESHOLD = 5;
```

to:

```js
export const DISCOUNT_THRESHOLD = 3;
```

Then redeploy or restart the local dev server and show the updated bill calculation.

## Submission Artifacts Included

- working Stage 3 codebase
- Supabase schema and seed files
- README with architecture diagram, setup, AI description, prompt, and model choice
- `SUBMISSION_CHECKLIST.md`
- demo/presentation support docs in `docs/`

## Still Needed from Your Team Before Final Submission

These items depend on your accounts and cannot be auto-generated without access:

- final **GitHub repository URL** with real multi-member commit history
- final **Vercel deployment URL**
- final **Supabase project URL** with grader access
- final **Loom recording URL**
- final **live presentation delivery**
