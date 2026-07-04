insert into public.menu_items (code, category, name, price)
values
  ('B1', 'base', 'Thin Crust', 149),
  ('B2', 'base', 'Thick Crust', 179),
  ('B3', 'base', 'Cheese Burst', 229),
  ('B4', 'base', 'Whole Wheat', 159),
  ('B5', 'base', 'Multigrain', 169),
  ('P1', 'pizza', 'Margherita', 299),
  ('P2', 'pizza', 'Chicago Deep Dish', 349),
  ('P3', 'pizza', 'Greek Mediterranean', 329),
  ('P4', 'pizza', 'California Veggie', 339),
  ('P5', 'pizza', 'Farm House', 319),
  ('P6', 'pizza', 'Pepperoni Classic', 369),
  ('P7', 'pizza', 'BBQ Chicken', 379),
  ('P8', 'pizza', 'Paneer Tikka', 349),
  ('T1', 'topping', 'Black Olives', 49),
  ('T2', 'topping', 'Extra Cheese', 69),
  ('T3', 'topping', 'Button Mushrooms', 49),
  ('T4', 'topping', 'Green Peppers', 39),
  ('T5', 'topping', 'Jalapenos', 39),
  ('T6', 'topping', 'Sun-Dried Tomatoes', 59),
  ('T7', 'topping', 'Caramelised Onions', 49),
  ('T8', 'topping', 'Sweet Corn', 39),
  ('T9', 'topping', 'Roasted Garlic', 49),
  ('T10', 'topping', 'Peri-Peri Drizzle', 59)
on conflict (code) do update
set category = excluded.category,
    name = excluded.name,
    price = excluded.price,
    is_active = true;

with order_one as (
  insert into public.orders (customer_name, phone, quantity, subtotal, discount, gst, total, payment_mode, ai_recommendation, created_at)
  values ('Raj Malhotra', '9876543210', 2, 1034.00, 0.00, 186.12, 1220.12, 'UPI', 'Repeat customer likely enjoys classic comfort combos.', '2026-07-01T12:15:00Z')
  returning id
),
order_two as (
  insert into public.orders (customer_name, phone, quantity, subtotal, discount, gst, total, payment_mode, ai_recommendation, created_at)
  values ('Aisha Khan', '9123456789', 5, 3080.00, 308.00, 498.96, 3270.96, 'Card', 'Great candidate for a vegetarian spicy combo.', '2026-07-01T19:40:00Z')
  returning id
),
order_three as (
  insert into public.orders (customer_name, phone, quantity, subtotal, discount, gst, total, payment_mode, ai_recommendation, created_at)
  values ('Karan Mehta', '9988776655', 3, 2118.00, 0.00, 381.24, 2499.24, 'Cash', 'Customer often prefers bold non-veg options.', '2026-07-02T20:10:00Z')
  returning id
),
order_four as (
  insert into public.orders (customer_name, phone, quantity, subtotal, discount, gst, total, payment_mode, ai_recommendation, created_at)
  values ('Neha Sharma', '9012345678', 1, 607.00, 0.00, 109.26, 716.26, 'UPI', 'Fast single-order user, likely good for quick upsell prompts.', '2026-07-02T13:05:00Z')
  returning id
)
insert into public.order_line_items (order_id, category, menu_item_id, item_code, item_name, unit_price, quantity, created_at)
select order_one.id, 'base', mi.id, 'B1', 'Thin Crust', 149, 2, '2026-07-01T12:15:00Z'::timestamptz from order_one, public.menu_items mi where mi.code = 'B1'
union all
select order_one.id, 'pizza', mi.id, 'P1', 'Margherita', 299, 2, '2026-07-01T12:15:00Z'::timestamptz from order_one, public.menu_items mi where mi.code = 'P1'
union all
select order_one.id, 'topping', mi.id, 'T2', 'Extra Cheese', 69, 2, '2026-07-01T12:15:00Z'::timestamptz from order_one, public.menu_items mi where mi.code = 'T2'
union all
select order_two.id, 'base', mi.id, 'B4', 'Whole Wheat', 159, 5, '2026-07-01T19:40:00Z'::timestamptz from order_two, public.menu_items mi where mi.code = 'B4'
union all
select order_two.id, 'pizza', mi.id, 'P8', 'Paneer Tikka', 349, 5, '2026-07-01T19:40:00Z'::timestamptz from order_two, public.menu_items mi where mi.code = 'P8'
union all
select order_two.id, 'topping', mi.id, 'T2', 'Extra Cheese', 69, 5, '2026-07-01T19:40:00Z'::timestamptz from order_two, public.menu_items mi where mi.code = 'T2'
union all
select order_two.id, 'topping', mi.id, 'T5', 'Jalapenos', 39, 5, '2026-07-01T19:40:00Z'::timestamptz from order_two, public.menu_items mi where mi.code = 'T5'
union all
select order_three.id, 'base', mi.id, 'B3', 'Cheese Burst', 229, 3, '2026-07-02T20:10:00Z'::timestamptz from order_three, public.menu_items mi where mi.code = 'B3'
union all
select order_three.id, 'pizza', mi.id, 'P6', 'Pepperoni Classic', 369, 3, '2026-07-02T20:10:00Z'::timestamptz from order_three, public.menu_items mi where mi.code = 'P6'
union all
select order_three.id, 'topping', mi.id, 'T1', 'Black Olives', 49, 3, '2026-07-02T20:10:00Z'::timestamptz from order_three, public.menu_items mi where mi.code = 'T1'
union all
select order_three.id, 'topping', mi.id, 'T10', 'Peri-Peri Drizzle', 59, 3, '2026-07-02T20:10:00Z'::timestamptz from order_three, public.menu_items mi where mi.code = 'T10'
union all
select order_four.id, 'base', mi.id, 'B2', 'Thick Crust', 179, 1, '2026-07-02T13:05:00Z'::timestamptz from order_four, public.menu_items mi where mi.code = 'B2'
union all
select order_four.id, 'pizza', mi.id, 'P7', 'BBQ Chicken', 379, 1, '2026-07-02T13:05:00Z'::timestamptz from order_four, public.menu_items mi where mi.code = 'P7'
union all
select order_four.id, 'topping', mi.id, 'T7', 'Caramelised Onions', 49, 1, '2026-07-02T13:05:00Z'::timestamptz from order_four, public.menu_items mi where mi.code = 'T7';
