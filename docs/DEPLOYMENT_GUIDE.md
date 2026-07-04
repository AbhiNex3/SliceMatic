# Deployment Guide

## 1. Push to GitHub

```bash
git init
git add .
git commit -m "Stage 3: Next.js + Supabase + OpenRouter implementation"
git branch -M main
git remote add origin <YOUR_GITHUB_REPO_URL>
git push -u origin main
```

## 2. Create Supabase Project
- Create a new Supabase project.
- Run `supabase/schema.sql` in the SQL editor.
- Run `supabase/seed.sql`.
- Create an admin user in Supabase Auth.
- Insert the admin role row in `public.profiles`.

## 3. Configure Environment Variables
Use the same values locally and in Vercel:

- `NEXT_PUBLIC_SUPABASE_URL`
- `NEXT_PUBLIC_SUPABASE_ANON_KEY`
- `SUPABASE_SERVICE_ROLE_KEY`
- `OPENROUTER_API_KEY`
- `OPENROUTER_MODEL`

## 4. Deploy on Vercel
- Import the GitHub repository into Vercel.
- Add all environment variables.
- Deploy.
- Test both `/` and `/admin` after deployment.

## 5. Final Verification Checklist
- Customer order flow works with valid input.
- Validation messages appear for invalid input.
- Order inserts appear in Supabase tables.
- AI recommendation is visible.
- Admin login works.
- Filters, metrics, and CSV export work.
- Public URL is live and shareable.
