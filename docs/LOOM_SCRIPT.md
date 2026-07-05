# SliceMatic Loom Presentation Script (3–5 Minutes)

Use this word-for-word script and action guide to record your presentation video of the LIVE Vercel deployment.

---

## 🎙️ Section 1: Intro (0:00 - 0:45)

### 🖥️ On Screen
- Open `https://stage3bundle.vercel.app` (homepage of the live app).
- Hover your mouse over the title: **SliceMatic Full-Stack Ordering App**.
- Point out the **Gourmet Pizza Image Carousel** auto-rotating on the right.
- Note the **Menu loaded Successfully** status badge indicating active Supabase connection.

### 🗣️ Voice Script
> *"Hello! Today I'm excited to walk you through SliceMatic—our premium, full-stack pizza ordering platform. The application is fully live and running on Vercel at stage3bundle.vercel.app, powered by a Supabase backend and OpenRouter for real-time AI suggestions.*
>
> *Looking at our clean main interface, we have a floating gutter background of mustard-yellow pizza murals. In the center, we are greeted by an auto-playing gourmet pizza image carousel rotating through our signature items like the Margherita, Chicago Deep Dish, and Mediterranean veggie pizzas. Above, our status badge confirms that our menu is loaded successfully from Supabase, ensuring live connection."*

---

## 🎙️ Section 2: Customer Flow & AI Suggestions (0:45 - 2:00)

### 🖥️ On Screen
1. Enter the name: `John Doe`
2. Enter the phone number: `9876543210`
3. Click **"Continue to menu"**.
4. Point out the **First-timer recommendation** box that appears in Step 2.
5. Highlight the text: *"As a first-time customer, we recommend our premium BBQ Chicken on a Cheese Burst base, topped with Extra Cheese, Sun-Dried Tomatoes, and Peri-Peri Drizzle..."*
6. Enter selections: Base Number `3` (Cheese Burst), Pizza Number `7` (BBQ Chicken), Toppings `2 6 10` (Extra Cheese, Sun-Dried Tomatoes, Peri-Peri Drizzle), and Quantity `5`.
7. Click **"Add to Cart"** and then **"Checkout"**.

### 🗣️ Voice Script
> *"Let's input a customer profile to start. I'll enter 'John Doe' with a standard mobile number and hit continue. Under the hood, SliceMatic queries our orders history database. Since this is a new customer, our system immediately triggers our custom first-time recommendation rule, suggesting our premium BBQ Chicken with our top 3 toppings. This calculation is handled locally, saving tokens and speeding up load times.*
>
> *I'll select those exact items: Cheese Burst base, BBQ Chicken, and toppings Extra Cheese, Sun-Dried Tomatoes, and Peri-Peri Drizzle, with a quantity of 5 to trigger our bulk discount. Let's add them to the cart and proceed to checkout."*

---

## 🎙️ Section 3: Pricing, Bulk Discounts & Checkout (2:00 - 3:00)

### 🖥️ On Screen
1. Hover over the pricing table in Step 3.
2. Point out:
   - **Subtotal**
   - **Bulk discount (10% for 5+ pizzas)**
   - **GST @ 18%** calculated on the discounted subtotal.
3. Click **"Proceed to payment"**.
4. In the payment dropdown, select **"UPI"**. Point out the QR code.
5. Click **"Confirm UPI Payment"**.
6. View the order success page with checkmark and the live order status tracker (from *Preparing Pizza* to *Packing Order*, *Picking Up*, and *On the Way*).

### 🗣️ Voice Script
> *"In the bill review, we see our pricing engine at work. Because we ordered 5 pizzas, we receive a 10% bulk discount. GST is correctly calculated at 18% on the post-discount price. Let's proceed to payment.*
>
> *We support three payment modes. For this walkthrough, we will choose UPI. Once we confirm the order, we are presented with our Live Order Status Tracker. This custom component uses CSS animations inside inline SVGs to guide the user through preparation, packaging, courier handoff, and transit, updating automatically every few seconds."*

---

## 🎙️ Section 4: Admin Panel & Funnel Analytics (3:00 - 4:45)

### 🖥️ On Screen
1. Navigate to the admin login page: `https://stage3bundle.vercel.app/auth/login`.
2. Enter credentials: `abhishek.j.desai@gmail.com` / `PizzaFlowAdmin2026!`.
3. Click **"Login"** and load the admin dashboard.
4. Hover over:
   - Analytics cards (Total Revenue: ₹2.4L+, Total Orders: 270+, Busiest Hour: 7 PM).
   - Scroll down to the **Stepwise Checkout Funnel Analytics** panel.
   - Point out the funnel conversion stages (Customer, Menu, Bill, Payment, Done), highlighting unique sessions, conversion percentages, and drop-off indicators.
   - Scroll down to the detailed orders list and show the **AI Recommendation** column containing the personalized recommendations for past orders.

### 🗣️ Voice Script
> *"Now, let's login to the Admin Dashboard. I'll sign in using our secure admin credentials. Here, we can immediately see the analytics charts and overall stats updated with over 250 orders, showing a peak dining hour at 7:00 PM and Margherita as our top-selling pizza.*
>
> *Scrolling down, we have our brand new Stepwise Checkout Funnel Analytics panel. This logs and tracks every stage of the customer journey—from the moment they enter their details, select items, review the bill, to making a payment. It calculates step-by-step conversions and drops in real time, helping us identify exactly where users drop off.*
>
> *Further down in our orders table, we can see the custom AI Recommendations generated for every customer order. Each recommendation is dynamically saved in our database to ensure personalized suggestions are persistent."*

---

## 🎙️ Section 5: Wrap-up (4:45 - 5:00)

### 🗣️ Voice Script
> *"That wraps up the full-stack walkthrough of SliceMatic. Every feature—from the dynamic carousel, AI recommendation engine, order trackers, and database RLS to the stepwise analytics funnel—is fully live, tested, and operational on Vercel. Thank you!"*
