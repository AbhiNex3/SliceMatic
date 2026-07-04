create extension if not exists pgcrypto;

create table if not exists public.profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  email text not null unique,
  role text not null default 'staff' check (role in ('admin', 'staff')),
  created_at timestamptz not null default timezone('utc', now())
);

create or replace function public.is_admin()
returns boolean
language sql
stable
as $$
  select exists (
    select 1
    from public.profiles
    where id = auth.uid() and role = 'admin'
  );
$$;


create table if not exists public.menu_items (
  id uuid primary key default gen_random_uuid(),
  code text not null unique,
  category text not null check (category in ('base', 'pizza', 'topping')),
  name text not null,
  price numeric(10,2) not null check (price >= 0),
  is_active boolean not null default true,
  created_at timestamptz not null default timezone('utc', now())
);

create table if not exists public.orders (
  id uuid primary key default gen_random_uuid(),
  customer_name text not null,
  phone text not null,
  quantity integer not null check (quantity between 1 and 10),
  subtotal numeric(10,2) not null check (subtotal >= 0),
  discount numeric(10,2) not null default 0,
  gst numeric(10,2) not null check (gst >= 0),
  total numeric(10,2) not null check (total >= 0),
  payment_mode text not null check (payment_mode in ('Cash', 'Card', 'UPI')),
  ai_recommendation text,
  created_at timestamptz not null default timezone('utc', now())
);

create table if not exists public.order_line_items (
  id uuid primary key default gen_random_uuid(),
  order_id uuid not null references public.orders(id) on delete cascade,
  category text not null check (category in ('base', 'pizza', 'topping')),
  menu_item_id uuid references public.menu_items(id),
  item_code text not null,
  item_name text not null,
  unit_price numeric(10,2) not null check (unit_price >= 0),
  quantity integer not null check (quantity between 1 and 10),
  created_at timestamptz not null default timezone('utc', now())
);

create index if not exists idx_menu_items_category on public.menu_items(category);
create index if not exists idx_orders_created_at on public.orders(created_at desc);
create index if not exists idx_orders_phone on public.orders(phone);
create index if not exists idx_order_line_items_order_id on public.order_line_items(order_id);

alter table public.profiles enable row level security;
alter table public.menu_items enable row level security;
alter table public.orders enable row level security;
alter table public.order_line_items enable row level security;

drop policy if exists "profiles_self_select" on public.profiles;
create policy "profiles_self_select"
on public.profiles for select
using (auth.uid() = id);

drop policy if exists "profiles_self_update" on public.profiles;
create policy "profiles_self_update"
on public.profiles for update
using (auth.uid() = id)
with check (auth.uid() = id);

drop policy if exists "menu_read_public" on public.menu_items;
create policy "menu_read_public"
on public.menu_items for select
using (is_active = true);

drop policy if exists "menu_admin_insert" on public.menu_items;
create policy "menu_admin_insert"
on public.menu_items for insert
with check (public.is_admin());

drop policy if exists "menu_admin_update" on public.menu_items;
create policy "menu_admin_update"
on public.menu_items for update
using (public.is_admin())
with check (public.is_admin());

drop policy if exists "menu_admin_delete" on public.menu_items;
create policy "menu_admin_delete"
on public.menu_items for delete
using (public.is_admin());

drop policy if exists "menu_admin_select" on public.menu_items;
create policy "menu_admin_select"
on public.menu_items for select
using (public.is_admin());

drop policy if exists "orders_insert_public" on public.orders;
create policy "orders_insert_public"
on public.orders for insert
with check (true);

drop policy if exists "line_items_insert_public" on public.order_line_items;
create policy "line_items_insert_public"
on public.order_line_items for insert
with check (true);

drop policy if exists "orders_admin_select" on public.orders;
create policy "orders_admin_select"
on public.orders for select
using (public.is_admin());

drop policy if exists "line_items_admin_select" on public.order_line_items;
create policy "line_items_admin_select"
on public.order_line_items for select
using (public.is_admin());

create table if not exists public.validation_logs (
  id uuid primary key default gen_random_uuid(),
  event_type text not null,
  message text not null,
  created_at timestamptz not null default timezone('utc', now())
);
alter table public.validation_logs enable row level security;

drop policy if exists "validation_logs_insert_public" on public.validation_logs;
create policy "validation_logs_insert_public"
on public.validation_logs for insert
with check (true);

drop policy if exists "validation_logs_admin_select" on public.validation_logs;
create policy "validation_logs_admin_select"
on public.validation_logs for select
using (public.is_admin());
