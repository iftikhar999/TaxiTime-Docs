# A&B TAXI — Passenger App Stitch Design Prompt

> Every screen below is based on actual backend models, API contracts, socket events, and business rules from the A&B TAXI platform. Nothing is generic — every field, status, and flow maps to real code.

---

## PLATFORM CONTEXT

A&B TAXI is a **multi-tenant** ride-hailing platform. Multiple taxi/delivery **companies** operate on the same platform. When a passenger opens the app, the system detects which companies serve their zone (via `POST /api/dispatch/zones/detect` with lat/lng). The passenger then **compares pricing across companies** before booking — this is NOT a single-provider app like Uber. Think of it as a marketplace of taxi companies.

**Service types offered:** TAXI, DELIVERY (subtypes: FOOD, GROCERY, PHARMACY, PACKAGE, DOCUMENT), COURIER (multi-stop logistics)

**Design specs:** iPhone 15 Pro frame (393×852). Dark navy (#0F172A) + white + electric blue (#3B82F6). Font: Inter or SF Pro. Icons: outlined (Lucide/Phosphor). Rounded corners, soft shadows, generous whitespace. Design every screen in both light and dark mode.

---

## FLOW 1: ONBOARDING & AUTH (4 screens)

### SCREEN 1.1 — SPLASH SCREEN
- Full-screen brand logo "A&B TAXI" centered
- Subtle gradient background (dark navy → deep blue)
- Tagline: "Your ride, your way"
- App checks `AsyncStorage` for existing `auth_token` and `refresh_token`
- If valid token found → auto-navigate to Home (skip login)
- If no token → navigate to Welcome after 2s

### SCREEN 1.2 — WELCOME CAROUSEL (3 slides)
- Slide 1: "Compare companies in your area" — illustration showing multiple company cards with prices
- Slide 2: "Track your driver live" — illustration of map with moving car icon
- Slide 3: "Pay your way — cash, card, or wallet" — illustration showing payment method icons
- Pagination dots, "Skip" top-right, "Get Started" on last slide

### SCREEN 1.3 — LOGIN SCREEN
- Phone number input with country code picker (default +61 Australia)
- OR divider
- Email + password fields
- "Log In" primary CTA → calls `POST /api/auth/login` → returns `{ user, token, refreshToken }`
- On success: stores `auth_token`, `refresh_token`, `user_profile` in AsyncStorage, connects socket to `/customer` namespace
- "Forgot Password?" link
- "Don't have an account? Sign Up" bottom link
- Social login: Apple, Google (icon buttons)
- Error state: "Invalid credentials" inline error below fields

### SCREEN 1.4 — REGISTRATION SCREEN
- Fields: firstName, lastName, phone (with country code), email, password
- Password strength indicator
- "By signing up you agree to Terms & Privacy Policy" checkbox
- "Create Account" CTA → calls `POST /api/auth/register`
- On success: returns `{ user, token, refreshToken }`, auto-login, navigate to Home
- User created with `role: PASSENGER`, `isVerified: false`
- Validation errors shown inline per field (from express-validator)

---

## FLOW 2: HOME & BOOKING (9 screens — CORE FLOW)

### SCREEN 2.1 — HOME SCREEN (Default State)
- Full-screen map (Google Maps or OpenStreetMap based on company_settings.mapProvider)
- Blue pulsing dot for current location (from `locationService.getCurrentLocation()` with 10m accuracy)
- Nearby available drivers shown as car icons on map (from socket `driver:location:update` events after zone detect)
- **TOP bar:** "Good morning, {user.firstName}" + profile avatar (left) + notification bell with unread badge count (right)
- **BOTTOM floating card** (bottom sheet, 30% height):
  - "Where are you going?" search input (magnifying glass icon)
  - Saved places row: 🏠 Home, 🏢 Work, + Add (from user.preferences.savedPlaces)
  - Recent destinations (last 3 from ride history, showing dropoff address)
- **FAB:** GPS crosshair button (right side) → re-centers map on current location
- **Service type pills** at top of bottom sheet: 🚕 Ride | 📦 Delivery | 🍔 Food (only shown if company supports multiple serviceModes)

### SCREEN 2.2 — DESTINATION SEARCH (Full Screen Overlay)
- Triggered when user taps "Where are you going?"
- **Top section:**
  - Back arrow (←)
  - Pickup input — pre-filled with current address, green dot indicator, editable
  - Dropoff input — focused/empty, red dot indicator
  - Vertical dotted line connecting dots
  - "+ Add Stop" text button (enables multi-stop, max 4 stops via job_stops model)
- **Below inputs:**
  - "Saved Places" horizontal chip scroll (Home, Work, custom)
  - "Recent" section — last 5 unique dropoff addresses from ride history
  - As user types → Google Places / OpenStreetMap autocomplete results (based on company placeApiProvider setting)
  - Each result: place name (bold) + full address (gray) + distance from current location (calculated via Haversine)

### SCREEN 2.3 — MULTI-STOP EDITOR (if "+ Add Stop" tapped)
- Same layout as 2.2 but with ordered stops:
  - A (Pickup) — green dot
  - B (Stop 1) — yellow dot
  - C (Stop 2) — yellow dot
  - D (Final Destination) — red dot
- Each stop: address text + X remove button
- Drag handles on left to reorder (maps to job_stops.stopOrder field)
- "+ Add Another Stop" (max 4 stops, maps to job.stopCount)
- "Confirm Route" button → calculates full route via Google Directions API (distance + duration for entire chain)

### SCREEN 2.4 — RIDE REQUIREMENTS (Inline or separate screen)
- Shown after destination is set, before company comparison
- **Passenger count:** stepper 1–6 (default 1)
- **Bags:** stepper 0–6 (default 0)
- **Special needs toggles:**
  - ♿ Wheelchair accessible (sets vehicleType → 'accessible', 1.2x multiplier)
  - 🚗 Tow service needed (sets vehicleType → 'tow', 2x multiplier)
- **Auto vehicle determination** (shown as recommendation, user can override):
  - passengers ≤ 2, no special → Economy (SEDAN, 1.0x)
  - passengers 3–4 → Sedan (SEDAN, 1.2x)
  - passengers 5–6 → Van (VAN, 1.3x)
  - wheelchair → Accessible (1.2x)
  - tow → Tow (2.0x)
- **Special instructions** text input (maps to job.instructions field)
- "Compare Prices" CTA button

### SCREEN 2.5 — COMPANY COMPARISON (Key differentiator screen)
**THIS IS WHAT MAKES A&B TAXI UNIQUE — passenger compares multiple taxi companies**

- Map showing route (pickup → stops → dropoff with blue polyline)
- Route info bar: "{distance} km • {duration} min" (from Google Directions API)
- **Bottom sheet (70% height, scrollable list of company cards):**

  Each company card:
  ```
  ┌─────────────────────────────────────────────┐
  │  [Company Logo]  QuickRide Sydney           │
  │  ★ 4.7 (2,341 rides) • 3 drivers nearby    │
  │  ─────────────────────────────────────────── │
  │  🚗 Economy     $12.50    ETA: 3 min        │
  │  🚙 Comfort     $18.00    ETA: 5 min        │
  │  🚐 Van         $22.00    ETA: 8 min        │
  │  ─────────────────────────────────────────── │
  │  💵 Cash  💳 Card  👛 Wallet                │
  │               [Book with QuickRide →]       │
  └─────────────────────────────────────────────┘
  ```

- Data source: `POST /api/dispatch/zones/calculate-fare` per company with vehicleType, distance, duration
- Each company shows:
  - Company name + logo
  - Average rating + total ride count
  - Available drivers count in zone
  - Fare per vehicle type (from company_tariffs: baseFare + perKmRate × distance)
  - Accepted payment methods (from company settings)
  - ETA to pickup per vehicle type
- Sorting options: "Cheapest" | "Fastest" | "Best Rated"
- Tapping "Book with {Company}" → proceeds to Screen 2.6

### SCREEN 2.6 — BOOKING CONFIRMATION
- Selected company name + logo at top
- Route summary: pickup → (stops) → dropoff with addresses
- Selected vehicle type + estimated fare + fare breakdown:
  ```
  Base fare:                $3.50
  Distance (8.3 km × $1.20): $9.96
  Time (22 min × $0.30):    $6.60
  Vehicle multiplier (1.0x):  —
  Surge (1.25x peak hour):  $5.02
  ────────────────────────────
  Estimated total:          $25.08
  ```
  (from pricingService: baseFare + perKmRate*distance + perMinuteRate*time, multiplied by peakHourMultiplier/weekendMultiplier/nightMultiplier/surgeMultiplier)
- **Payment method selector:**
  - 💳 Visa •••• 4242 (default) — chevron to change
  - Options: CASH, CARD, WALLET, DIGITAL_WALLET, BANK_TRANSFER
- **Promo code row:** "🎟️ Add promo code" → opens inline input
  - Validates via `POST /api/promo-codes/validate` with code, orderAmount, serviceType
  - Shows discount: "WELCOME20 — 20% off (-$5.02)" (discountType: PERCENTAGE or FLAT)
  - Validation rules: isActive, within date range, maxUses not exceeded, per-user limit not exceeded, minOrderAmount met
- **Schedule toggle:** "Now" or "Schedule" (calendar + time picker in 15-min intervals → sets job.scheduledAt)
- **"Confirm Booking — $25.08"** CTA button
  - Creates job via `POST /api/public/dispatch/jobs` with:
    ```
    companyId, jobType: "TAXI", pickupAddress, pickupLatitude, pickupLongitude,
    dropoffAddress, dropoffLatitude, dropoffLongitude, vehicleType, scheduledTime,
    paymentMethod, customer: { firstName, lastName, email, phone },
    specialRequests (instructions), channel: "PASSENGER_APP"
    ```
  - Response: job with status `UNASSIGNED`, jobId format `JOB_{timestamp}_{random}`
  - Navigate to searching screen

### SCREEN 2.7 — SEARCHING FOR DRIVER
- Map with route visible (grayed slightly)
- Animated bottom sheet:
  - Pulsing radar/ripple animation centered on pickup location
  - "Looking for a driver..." text
  - Vehicle type + estimated fare shown
  - "Cancel" text button
  - Timer showing elapsed search time
- **Real-time status via socket events:**
  - Job goes UNASSIGNED → system creates offers for nearest drivers (up to 5)
  - Each offer has timeout: 30s (FEATURE_JOB_FLOW_V2) or 120s (legacy)
  - If offer EXPIRED/REJECTED → system retries (max 3 attempts via MAX_RETRY_ATTEMPTS)
  - Listen for `job:status:changed` event for status transitions
- If no driver found after all retries → "No drivers available. Try again?" with retry/cancel options

### SCREEN 2.8 — DRIVER ASSIGNED & EN ROUTE TO PICKUP
- Triggered by socket event `job:assigned` / `job:accept` → status becomes ACCEPTED
- Map showing:
  - Driver car icon (rotates with heading from `driver:location:update` socket events)
  - Blue route line from driver current position to pickup
  - Pickup pin (green) with address label
  - Real-time ETA to pickup updating from `ride:eta:update` events
- **Top bar:** "Driver on the way • {ETA} min"
- **Bottom card:**
  ```
  ┌──────────────────────────────────────────────┐
  │ [Driver Avatar]  {driver.firstName} {initial}│
  │ ★ {driver.rating.average} ({rating.count})   │
  │ {vehicle.make} {vehicle.model} • {color}     │
  │ Plate: {vehicle.plateNumber}                 │
  │ ───────────────────────────────────────────── │
  │ 📞 Call    💬 Message    ❌ Cancel            │
  │ ───────────────────────────────────────────── │
  │ Pickup: {pickupAddress}                      │
  │ Dropoff: {dropoffAddress}                    │
  │ Est. fare: ${estimatedPrice} • {vehicleType} │
  └──────────────────────────────────────────────┘
  ```
- "Share trip" icon top-right (share ETA link with contacts)
- Cancel button → calls `POST /api/jobs/{jobId}/cancel`, marks offers EXPIRED, assignments CANCELLED
- **Cancellation rule:** Can only cancel before status IN_PROGRESS (once picked up, cannot cancel from app)

### SCREEN 2.9 — DRIVER ARRIVED AT PICKUP
- Triggered by socket `driver:arrived` event OR geofence trigger (100m from pickup)
- Same layout as 2.8 but:
  - Header: "Your driver has arrived!"
  - Haptic vibration + push notification
  - Driver's exact pin on map at pickup location
  - Vehicle details highlighted (color, plate) to help passenger identify
  - Info: "Look for the {color} {vehicle.make} — plate {plateNumber}"
  - No countdown timer (A&B TAXI doesn't have auto-cancel on driver wait, but NOSHOW status exists for dispatcher to mark)

---

## FLOW 3: ACTIVE RIDE / LIVE TRACKING (4 screens)

### SCREEN 3.1 — RIDE IN PROGRESS
- Triggered by status transition to STARTED / IN_PROGRESS (socket `job:status:changed`)
- Full map showing:
  - Car icon moving in real-time (interpolated between `driver:location:update` events, includes heading + speed)
  - Blue polyline: remaining route to destination
  - Gray polyline: completed portion
  - Destination pin (red)
- **Top bar:** "On the way to {dropoffAddress} • {remainingMinutes} min"
- **Progress bar:** showing ride completion % (based on distance traveled vs total)
- **Bottom card (compact):**
  - Driver name + photo (small)
  - **Live fare meter** (from `meter:telemetry` socket events):
    ```
    Current fare: $12.40
    Distance: 5.2 km | Time: 14 min | Waiting: 0 min
    ```
    (telemetry payload: elapsedSeconds, distanceMeters, waitingSeconds, currentFare)
  - Expandable fare breakdown:
    - Base: $3.50
    - Distance (5.2 km): $6.24
    - Time (14 min): $4.20
    - Waiting (0 min): $0.00
    - Surge (1.0x): —
  - Quick actions: 📞 Call | 💬 Message
  - 🚨 Safety button (top-right, small)

### SCREEN 3.2 — RIDE IN PROGRESS (Multi-Stop Variant)
- Same as 3.1 but with stop progress indicator at top:
  - ● ── ◐ ── ○ ── ○ (A: Done → B: Current → C: Next → D: Final)
  - Each dot labeled with stop address (truncated)
  - "Arriving at Stop 1 in 2 min"
  - At each stop: driver status transitions (ARRIVED at stop → waiting → continues)
- Meter continues running through all stops (waitingSeconds increments at stops)

### SCREEN 3.3 — APPROACHING DESTINATION
- Map zoomed in on destination area
- "Arriving in ~1 min" prominent header
- Fare summary preview (from latest meter:telemetry):
  - Total distance, duration, current fare
- Payment method shown: "Paying with {paymentMethod}"
- If CARD/WALLET: "Payment will be charged automatically"
- If CASH: "Please have ${currentFare} ready"

### SCREEN 3.4 — SAFETY SCREEN (🚨 button)
- "Emergency Services" — Call 000 (red button)
- "Share live location" — shares real-time tracking link with trusted contacts
- "Report an issue" → opens support chat (messages API with messageType: SYSTEM)
- Trip details displayed: driver name, phone, vehicle plate, current location, job ID
- Trip route shown on mini-map

---

## FLOW 4: RIDE COMPLETION & RATING (3 screens)

### SCREEN 4.1 — RIDE COMPLETED
- Triggered by `job:completed` socket event + `payment:collected` event
- Clean card layout:
  - ✅ "Ride Completed" header
  - Static mini-map showing completed route
  - **Fare breakdown** (from payment record):
    ```
    Base fare:              ${payment.baseAmount}
    Distance (X km):        calculated
    Time (Y min):           calculated
    Waiting (Z min):        calculated
    Surge multiplier:       if applicable
    Promo discount:        -${payment.discounts}
    ───────────────────────
    Total:                 ${payment.amount}
    Tip:                   ${payment.tips}
    ```
  - Payment status: "Paid with {paymentMethod}" ✓ (status: PAID/COMPLETED)
  - If payment FAILED: "Payment failed — retry" button → `POST /api/payments/create-intent`
  - "Email receipt" link
  - "Rate your driver" CTA button

### SCREEN 4.2 — RATE YOUR DRIVER
- Driver avatar (large, centered)
- Driver name: "{firstName} {lastName initial}"
- 5-star rating selector (tap to set, stars animate, maps to `rating` field: Int 1-5)
- **Quick feedback tags** (multi-select pills, maps to `tags` String[] field):
  - Positive: "Great conversation", "Clean car", "Smooth driving", "Professional", "Knew the route", "On time"
  - Negative: "Late arrival", "Rude", "Dirty car", "Unsafe driving", "Wrong route"
- Optional comment text field (maps to `comment` field)
- "Submit Rating" CTA → calls `POST /api/ratings` with:
  ```
  { tripId: ride.id, rateeId: driver.userId, rating: 1-5, comment, tags }
  ```
- "Skip" text link → navigates to home
- After submit: updates driver's aggregated rating (average + count + distribution)

### SCREEN 4.3 — TIP YOUR DRIVER
- Shown after rating (only if paymentMethod is CARD or WALLET, not CASH)
- "Would you like to tip {driverName}?"
- Quick amounts: $2 | $5 | $10 | Custom input
- Charged to same payment method
- Creates payment with `tips` field populated
- Maps to `job.tipAmount` (Decimal) field
- "No thanks" link → home

---

## FLOW 5: RIDE HISTORY (3 screens)

### SCREEN 5.1 — RIDE HISTORY LIST
- **Tabs:** "Upcoming" (scheduledAt in future) | "Completed" (status: COMPLETED/FINISHED) | "Cancelled" (status: CANCELLED)
- Data from `GET /api/dispatch/customer/jobs` (paginated, filtered by status)
- Each ride card:
  ```
  ┌────────────────────────────────────────────────┐
  │ 📍 {pickupAddress} → {dropoffAddress}          │
  │ {createdAt formatted} • {company.name}         │
  │ {vehicleType} • ${finalAmount} • ★ {rating}    │
  │ Status: {status badge with color}               │
  │                     [TAXI] or [DELIVERY] badge  │
  └────────────────────────────────────────────────┘
  ```
- Status badge colors:
  - COMPLETED/FINISHED: green
  - CANCELLED: red
  - IN_PROGRESS/STARTED: blue (pulsing)
  - PENDING/UNASSIGNED: yellow
  - NOSHOW: orange
- Pull-to-refresh + infinite scroll pagination
- Empty state per tab with illustration

### SCREEN 5.2 — RIDE DETAIL
- Static mini-map showing route (from `GET /api/dispatch/tracking/{jobId}` locationHistory)
- Pickup → (Stops) → Dropoff with addresses and timestamps:
  - Requested: {createdAt}
  - Accepted: {acceptedAt} (from ride record)
  - Picked up: {pickedUpAt}
  - Completed: {completedAt}
- Driver info: avatar, name, rating, vehicle (make, model, color, plate)
- Company name + logo
- Fare breakdown (from fareBreakdown JSON or payment record)
- Payment: method + status (PAID/REFUNDED/FAILED)
- "Rebook this ride" → pre-fills booking with same pickup/dropoff/vehicleType
- "Report an issue" → support chat with jobId context
- "Download receipt" → generates PDF/email receipt
- If ride had promo: "Promo: {promoCode} — saved ${discountAmount}"

### SCREEN 5.3 — SCHEDULED RIDES
- List of jobs where `scheduledAt` is in the future and status is PENDING/UNASSIGNED
- Each card: scheduled date/time, pickup, dropoff, company, vehicle type, estimated fare
- "Edit" → modify time/address (if status still PENDING)
- "Cancel" → `POST /api/jobs/{jobId}/cancel`
- "Book a scheduled ride" button → booking flow with schedule toggle pre-selected

---

## FLOW 6: PAYMENTS & WALLET (4 screens)

### SCREEN 6.1 — PAYMENT METHODS
- **Default method** (highlighted):
  - 💳 Visa •••• 4242 ✓
- **Other methods** (from `GET /api/payments/methods`):
  - 💳 Mastercard •••• 8910
  - 💵 Cash
  - 👛 Wallet (balance: ${walletBalance})
  - Apple Pay / Google Pay (if DIGITAL_WALLET supported by company)
- "+ Add Payment Method" button
- Swipe to delete (except Cash, which is always available)
- Tap to set as default

### SCREEN 6.2 — ADD CARD
- Stripe Elements-style card input (uses Stripe React Native SDK):
  - Card number with auto-detected brand icon (Visa/MC/Amex)
  - Expiry MM/YY
  - CVC
  - Cardholder name
  - "Set as default" toggle
- "Add Card" CTA → calls `POST /api/payments/create-intent` to set up Stripe customer
  - Uses `stripeCustomerId` from user.preferences
  - Returns Stripe `ephemeralKey` + `customer` ID for mobile SDK
  - Company's `stripePublicKey` used for Stripe initialization
- "Payments secured by Stripe 🔒" badge

### SCREEN 6.3 — WALLET SCREEN
- **Balance card** (gradient, prominent): "$25.00"
  - Balance from `GET /api/payments/wallet/balance`
- **"Top Up" button** → amount selector: $10, $20, $50, $100, Custom
  - Charges via `POST /api/payments/wallet/topup` with amount + paymentMethodId
- **"Withdraw" button** → `POST /api/payments/wallet/withdraw` with amount + bankDetails
- **Transaction history** (from `GET /api/payments/wallet/transactions`, paginated):
  ```
  +$50.00 — Top up via Visa         Today 2:30 PM     (green)
  -$13.40 — Ride to Airport         Yesterday 8:15 AM  (red)
  +$5.00  — Promo credit WELCOME20  Dec 10             (green)
  -$25.08 — Ride to CBD             Dec 9              (red)
  +$2.00  — Refund (Trip #4521)     Dec 8              (green)
  ```
- Each transaction: type icon, description (with ride destination or promo code), amount, date
- Filter by type: All | Rides | Top-ups | Refunds | Promos

### SCREEN 6.4 — PROMO CODES
- Input: "Enter promo code" + "Apply" button
  - Validates via `POST /api/promo-codes/validate` with code + serviceType
  - Shows result: "{code} — {discountType} {discountValue}% off" or "${discountValue} off"
  - Error states: "Code expired", "Code already used", "Minimum order ${minOrderAmount} required", "Not valid for {serviceType}"
- **Active promos:**
  - "WELCOME20 — 20% off next ride (max $10 discount, expires {validUntil})"
  - "AIRPORT10 — $10 off airport rides (TAXI only)"
- **Expired promos** (grayed out, collapsed section)
- Each promo shows: code, discountType (PERCENTAGE/FLAT), value, maxDiscount, validUntil, serviceType restriction

---

## FLOW 7: PROFILE & SETTINGS (4 screens)

### SCREEN 7.1 — PROFILE SCREEN
- Profile photo (editable, camera overlay) — maps to `user.avatar`
- Name: {firstName} {lastName} (editable)
- Email: {email} (editable)
- Phone: {phone} (editable)
- My rating: ★ {rating.average} ({rating.count} rides)
- **Section links:**
  - 🏠 Saved Places
  - 💳 Payment Methods → Flow 6.1
  - 🎟️ Promo Codes → Flow 6.4
  - 📋 Ride History → Flow 5.1
  - 👛 Wallet → Flow 6.3
  - ⚙️ Settings → Screen 7.3
  - ❓ Help & Support → Screen 7.4
  - 🚪 Log Out → clears AsyncStorage tokens, disconnects socket, navigates to Login

### SCREEN 7.2 — SAVED PLACES
- Home (address, editable, maps to user.preferences.savedPlaces)
- Work (address, editable)
- Custom places (name + address)
- "+ Add a Place" → name input + address search (same autocomplete as booking)
- Swipe to delete custom places
- Stored in `user.preferences.savedPlaces` JSON array

### SCREEN 7.3 — SETTINGS
- **Notifications:** Push toggle, Email toggle, SMS toggle (maps to device FCM registration via `POST /api/notifications/register-device`)
- **Language:** selector (from company_settings.defaultLanguage, default "en")
- **Currency display:** from company_settings.defaultCurrency (informational)
- **Map type:** Standard / Satellite (stored in local preferences)
- **Dark mode:** toggle (stored locally)
- **Accessibility:** Larger text, High contrast
- **"Delete Account"** (red) → confirmation modal → soft delete (sets user.deletedAt)
- App version at bottom

### SCREEN 7.4 — HELP & SUPPORT
- "Report a trip issue" → select from recent rides → issue category dropdown:
  - "Driver issue", "Payment issue", "Route issue", "Lost item", "Safety concern", "Other"
  - Creates support message via `POST /api/messages` with `messageType: SYSTEM`, `jobId` context
- **FAQ accordion** (common questions)
- **Live chat** → `POST /api/messages` with support receiver, shows conversation UI
- "Call Support" → company support phone number (from company settings)
- "Email Support" → company support email

---

## FLOW 8: NOTIFICATIONS (1 screen)

### SCREEN 8.1 — NOTIFICATIONS CENTER
- Data from `GET /api/notifications?page=1&limit=20`
- Unread count badge from response `unreadCount` field
- **Segments:** "All" | "Rides" | "Payments" | "Promos"
  (filtered by notification.type: JOB_* | PAYMENT_* | PROMOTION | SYSTEM_ALERT)
- Each notification:
  ```
  [Type Icon]  {title}
  {body}
  {createdAt relative: "2 hours ago"}
  {unread: blue dot indicator if isRead=false}
  ```
- Notification types and their icons:
  - JOB_ASSIGNED: 🚗 "Driver assigned to your ride"
  - JOB_ACCEPTED: ✅ "Driver accepted — on the way"
  - JOB_STARTED: 🚀 "Your ride has started"
  - JOB_COMPLETED: 🏁 "Ride completed — rate your driver"
  - PAYMENT_RECEIVED: 💳 "Payment of ${amount} processed"
  - PROMOTION: 🎟️ "New promo code available!"
  - SYSTEM_ALERT: ℹ️ System message
- Tap notification → deep link based on notification.data JSON (e.g., jobId → ride detail)
- Swipe to dismiss → `DELETE /api/notifications/{id}`
- "Mark all as read" → `PUT /api/notifications/read-all`

---

## FLOW 9: IN-RIDE MESSAGING (2 screens)

### SCREEN 9.1 — CHAT WITH DRIVER (During Active Ride)
- Data from `GET /api/messages/job/{jobId}` (messages for this specific ride)
- Chat bubble UI:
  - Outgoing (right, blue): passenger messages
  - Incoming (left, gray): driver messages
  - System messages (centered, muted): "Driver is 2 min away" (messageType: SYSTEM)
- **Quick reply suggestions** (pre-built pills above input):
  - "I'm outside", "On my way down", "5 minutes", "I'm at the pickup", "Can you wait?"
- Text input + send button → `POST /api/messages` with:
  ```
  { receiverId: driver.userId, content, messageType: "TEXT", jobId }
  ```
- Image attachment support (messageType: "IMAGE", attachments JSON)
- Location sharing (messageType: "LOCATION", content: lat/lng JSON)
- "📞 Call Driver" button in header → native phone dialer with driver.phone
- Header: driver avatar + name + "Active ride"
- Messages marked as read on view → `PUT /api/messages/{id}/read`

### SCREEN 9.2 — SUPPORT CHAT
- Same chat UI
- Header: "Support • Trip #{jobId}" (context for support agent)
- File/image attachment option
- System auto-responses for common queries
- Data: `GET /api/messages/conversation/{supportUserId}`

---

## FLOW 10: DELIVERY & COURIER BOOKING (3 screens)

### SCREEN 10.1 — SERVICE TYPE SELECTOR
- Shown on Home screen as pills, or as full screen if company has multiple serviceModes
- Cards:
  - 🚕 **TAXI** — "Get a ride anywhere"
  - 📦 **DELIVERY** — "Send a package" (subtypes below)
  - 🍔 **FOOD** — "Order food delivery"
  - 📮 **COURIER** — "Multi-stop logistics"
- Only show services enabled in company's `serviceModes` JSON config
- Selecting TAXI → standard booking flow (Flow 2)
- Selecting DELIVERY/FOOD → Screen 10.2
- Selecting COURIER → Screen 10.3

### SCREEN 10.2 — DELIVERY BOOKING
- Pickup address + Dropoff address (same search as ride)
- **Delivery type selector** (maps to `deliveryType` enum):
  - FOOD | GROCERY | PHARMACY | PACKAGE | DOCUMENT
- **Package details:**
  - Description text field
  - Size: Small / Medium / Large (affects vehicle type)
  - "Fragile" toggle
  - Photo of package (camera, stored in job.serviceMetadata)
- **Contact info:**
  - Pickup contact: name + phone (maps to pickupContactName, pickupContactPhone)
  - Dropoff contact: name + phone (maps to dropoffContactName, dropoffContactPhone)
- **Delivery windows** (optional):
  - Pickup window: start time → end time (maps to pickupWindowStart/End)
  - Dropoff window: start time → end time (maps to dropoffWindowStart/End)
- **Proof of delivery options** (maps to `proofRequired` + `podType`):
  - None | Photo | Signature | PIN code | Note
- Special instructions (maps to job.instructions)
- Fare estimate (same pricing engine)
- "Book Delivery" CTA → creates job with type: DELIVERY

### SCREEN 10.3 — COURIER / MULTI-STOP BOOKING
- Same as delivery but with:
  - Multiple pickup AND dropoff points (up to 4 stops)
  - Each stop: address + contact name + contact phone + instructions
  - Stop order (draggable, maps to job_stops.stopOrder)
  - "Return to sender" toggle (maps to job.returnToSender Boolean)
  - Package details per stop
  - Total route shown on map with all pins
- Creates job with type: COURIER, multiple job_stops records

---

## GLOBAL UI ELEMENTS

### BOTTOM TAB BAR (persistent on main screens)
- 🏠 Home | 🕐 Activity (ride history) | 💬 Messages | 👤 Account
- Messages tab shows unread badge (from `GET /api/messages/conversations` unreadCount)

### LOADING STATES
- Skeleton shimmer for lists (ride history, notifications, transactions)
- Map: spinner overlay while loading tiles
- Buttons: loading spinner replacing text, disabled state

### ERROR STATES
- Network error banner (top, orange): "No internet connection — retries in {seconds}s"
  (apiClient auto-retries 3x with exponential backoff on 408, 429, 500-504)
- Location permission denied modal: "Enable location to book rides" with "Open Settings" button
- Payment failed alert: "Payment failed — {failureReason}" with "Try again" → retry intent
- 401 Unauthorized: auto-attempts token refresh → if fails, force logout to login screen

### EMPTY STATES
- Ride history: Car illustration + "No rides yet — book your first ride!"
- Notifications: Bell illustration + "You're all caught up"
- Messages: Chat illustration + "No messages — start a ride to chat with your driver"
- Wallet transactions: Wallet illustration + "No transactions yet"

### TOAST NOTIFICATIONS (react-native-toast-message)
- Success: green top banner (e.g., "Ride booked successfully")
- Error: red top banner (e.g., "Could not cancel ride")
- Info: blue top banner (e.g., "Driver is nearby")

### DARK MODE
- Dark: #0F172A background, #1E293B cards, white text, #3B82F6 accents
- Light: #FFFFFF background, #F8FAFC cards, #0F172A text, #3B82F6 accents
- All screens designed in BOTH modes

### MAP STYLES
- Light mode: standard Google Maps / OSM tiles
- Dark mode: dark map style with muted colors
- Driver car markers: small vehicle icon with heading rotation
- Route polyline: #3B82F6 (electric blue), 4px width
- Pickup pin: green (#22C55E)
- Stop pins: yellow (#EAB308)
- Dropoff pin: red (#EF4444)
- Geofence circle (100m) shown around pickup when driver is nearby

---

## TOTAL: 39 screens across 10 flows

Every field, status, event, and business rule maps directly to the A&B TAXI backend.
Design each screen as a separate frame. Use real Australian placeholder data (Sydney addresses, AUD currency, +61 phone numbers).
Maintain visual consistency across all screens.
