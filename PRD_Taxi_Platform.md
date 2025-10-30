# Taxi, Delivery, and Dispatch Platform — Product Requirements Document (PRD)

## Executive Summary
- Multi-tenant SaaS platform for taxi rides, food and courier deliveries, and dispatch operations with website booking, Android/iOS passenger and driver apps (driver offline mode), VOIP, and CCTV integrations.
- Admin consoles: Super Admin (platform owner), Owner Panel (tenant/company admins), and Dispatch Console.
- Centralized global configuration (Super Admin) with per-company overrides (Owner Panel). Real-time tracking, flexible pricing/tariffs, robust reporting, and strong security/compliance.

## Release Alignment
- **Version 0 (legacy baseline)**: TaxiTime stack with Express + Sequelize backend, Vite dispatch console, and React Native driver app delivering single-tenant dispatch, live tracking, Stripe payments, and offline-aware mobile flows.
- **Version 1 (current codebase)**: Prisma-backed multi-tenant foundation with Super Admin web app, basic passenger site, and passenger mobile shell. Immediate objective is to close functional gaps to Version 0 for taxi/dispatch flows while retaining multi-tenant data model and theming.
- **Future phases**: Broader delivery/merchant workflows, VOIP/CCTV integrations, and advanced analytics introduced incrementally once Version 0 parity for taxi operations is met.

_Status Legend used below: **[Parity]** = required for Version 0 feature parity, **[MVP]** = committed for Version 1 parity release, **[Future]** = backlog/enhancement._

## Goals
- Deliver Version 0 taxi dispatch experience on the new multi-tenant architecture before expanding scope.
- End-to-end lifecycle for rides and deliveries: quote, match, execute, pay, and report.
- Configurable zones, tariffs, currencies, languages, and time zones.
- High-availability dispatch and offline-first driver app.
- Tenant isolation with auditing and granular access controls.

## Non-Goals
- Build proprietary maps/routing; integrate with reputable third-party providers.
- Act as a financial institution; rely on payment gateways for payouts.
- Long-term CCTV archival; provide integration and short, configurable retention.
- Ship food/courier, VOIP, or CCTV features before Version 0 taxi parity is reached on Version 1 architecture.

## Personas & Roles
- Super Admin: platform-wide control, configuration, pricing packages, compliance.
- Company Owner/Admin: company config, fleet, pricing, dispatch policies, reporting.
- Dispatcher: create/assign/monitor jobs, messaging, alarms.
- Driver: accept/complete jobs, navigate, manage shifts and documents, earnings.
- Passenger/Customer: book rides/deliveries, track, pay, rate, support.
- Merchant (Food/Courier): menu/catalog, orders, availability, commissions.
- Support Agent: tickets, refunds, disputes, moderation.

## System Overview
- Architecture: multi-tenant (single codebase), tenant scoping via `company_id` and RBAC.
- Core services: Auth/Identity, Companies/Tenants, Pricing/Tariffs, Dispatch, Trips/Orders, Payments/Billing, Notifications/Messaging, Content/CMS, Reporting/Analytics, VOIP/CCTV.
- Channels: Website (marketing + booking), Owner Panel, Dispatch Console, Passenger App (Android/iOS), Driver App (Android/iOS), Public/Partner APIs.

## Website
_Status: **[Parity]** booking widget + tenant CMS; **[MVP]** marketing site, quote flow, company signup; **[Future]** full CMS-driven support knowledge base and advanced localization tooling._
- Marketing: Home, Pricing, Features, How it Works, FAQs, Contact, Careers, Legal.
- Booking Widget: pickup/dropoff, now/later scheduling, vehicle type, passenger count, multi-stop, price estimate, promo entry, accessibility options.
- Accounts: passenger/company signup/login; passwordless/OTP optional.
- Localization: language switcher, currency display, region-aware content.
- CMS: navigation, hero banners, page sections editable via Super Admin.
- SEO: metadata, sitemaps, structured data (schema.org Service/Organization).
- Support: help center, ticket form, live chat integration.

## Super Admin
_Status: **[Parity]** tenant/driver/zone/tariff configuration; **[MVP]** master data + company lifecycle; **[Future]** SaaS packaging, VOIP/CCTV controls, enterprise SSO._
- Dashboard: platform KPIs (GMV, rides, deliveries, active drivers, conversion, cancellations, ratings, churn, regions heatmap).
- Master Data:
  - Service Countries, Regions, Zones (geofences), POIs.
  - Currencies (FX rates manual/API), Units (metric/imperial), Time Zones.
  - Payment Types (card, wallet, cash, invoice), Providers and routing rules.
  - Vehicle Types (capacity, luggage, accessibility), variants and constraints.
  - Travel Entities: ride/delivery types; parcel sizes and categories.
  - Company Hours, Global Holidays, Peak/Surge windows.
  - Distance/Time sources and map provider settings.
- Portal Content (CMS): website pages/sections, app snippets, legal docs, maintenance mode, upgrade banners, store links.
- Registration Packages (SaaS plans):
  - Fleet tiers (driver/vehicle caps), feature toggles, region access.
  - Pricing per tier, add-ons (VOIP, CCTV, white-label), trials, overage rules.
- Company Lifecycle:
  - Status: pending, active, suspended, closed; KYC requirements; approval workflow.
- Food & Courier Control:
  - Enable per company; manage merchants, categories, commission rates.
  - Delivery fee strategies (distance, zones, demand), packaging options.
- Global Settings:
  - Pricing defaults, surge bands, cancellation and waiting fees, toll handling.
  - Driver compliance rules (required docs, expirations, reminders).
  - Feature flags (offline mode, multi-stop, pooling, child seat, etc.).
- Security & Audit:
  - Role templates, SSO for enterprise tenants, IP allowlists for owner/dispatch.
  - Audit log for admin actions and sensitive events.
- Reports:
  - Platform-wide KPIs, exports (CSV scheduling), data retention controls.

## Owner Panel (Company Admin)
_Status: **[Parity]** fleet/driver/tariff configuration and dispatch policy controls; **[MVP]** dashboards, billing, geofence/tariff CRUD; **[Future]** full promotions engine, B2B invoicing, trip replay._
- Billing/Subscriptions:
  - Current plan, usage, overage alerts, invoices, payment methods, receipts.
- Company Dashboard:
  - KPIs: rides/orders, acceptance rate, on-time %, cancellations, revenue, driver utilization, heatmaps.
- Company Settings:
  - General: branding, contacts, service areas, operating hours, feature toggles.
  - Dispatch: auto-assign rules, offer radius, batch size, priorities, escalation.
  - Assessment: driver scoring, acceptance SLA, penalties/bonuses.
  - Notifications: templates, channels, sender IDs, rate limits.
  - Payments: cash enabled, card-only, wallet, payout schedule, tips policy.
- Service Areas & Zones:
  - Create/edit geofences; per-zone tariffs, surge, special rules; airport/POI zones.
- Vehicles & Drivers:
  - Vehicle inventory; registration/insurance/inspection docs.
  - Driver profiles; onboarding checklist; shifts; device assignment; status.
- Tariffs & Promos:
  - Pricing: flat, distance-time, zone matrices, time-of-day; fees (base, per km/mile, per minute, minimum, waiting, airport, tolls, extra stops, accessibility).
  - Promotions: vouchers, referrals, first-ride, time-limited, eligibility rules and limits.
- Dispatch Tools:
  - Manage dispatchers, roles/permissions, shift scheduling, workload views.
- Messaging & Ratings:
  - Driver–passenger messaging, rating thresholds, auto-moderation, block rules.
- Reports:
  - Earnings by driver/vehicle, hours worked, cancellations, cohorts, heatmaps.
- Trip Replay:
  - Map trace, timestamps, events, speed, offers/assignment history.
- Customers & Invoicing:
  - Profiles, saved places, blocklist, support tickets; B2B accounts, monthly invoices, PO/credit limits.

## Dispatch Console
_Status: **[Parity]** job buckets, manual/auto assignment, live map, messaging; **[MVP]** job lifecycle dashboards with live driver telemetry; **[Future]** delivery workflows, alarm center, bulk tooling._
- Job Buckets:
  - Create, Unassigned, Offer, Assigned, Active, Delivered/Completed, Closed, Cancelled.
- Create Jobs:
  - On-demand/scheduled; pickup/dropoff; multi-stop; requirements (capacity, accessibility); customer assignment; special instructions.
- Offer/Assign:
  - Auto-offer by radius or top-N; manual assign; SLA timers; escalation chain; batch/round-robin.
- Monitoring:
  - Live map with drivers/jobs; ETAs; traffic; alarms (late pickup, stalled, deviation).
- Filters/Search:
  - Status, time, zone, driver, vehicle type, VIP, tags; full-text.
- Bulk Actions:
  - Reassign, cancel (reason codes), add notes, broadcast messages.
- Messages:
  - Dispatcher ↔ driver/passenger; templates; quick replies.
- Alarms & Safety:
  - Panic events, speeding, geofence/route deviation; escalation contacts.
- Deliveries:
  - Packages, signatures/photos, proof-of-delivery, multi-stop sequences, returns.

## Food Delivery & Courier
_Status: **[Future]**. Documented for roadmap continuity once taxi parity ships._
- Merchants:
  - Registration/KYC; menus/catalogs; opening hours; availability; commission setup.
- Orders:
  - POS integrations; online menu; modifiers/combos; coupons; order throttling.
- Courier:
  - Package sizes/weights; fragile handling; contactless; pickup/drop instructions.
- Pricing:
  - Delivery fee computation (distance/time/zones/demand); driver pay rules.
- Workflow:
  - Received → prep → ready → assigned → picked up → delivered → proof captured → closed.
- SLA/Quality:
  - On-time pickup/delivery; refunds/compensation; re-delivery policies.
- Visibility:
  - Tracking link; ETA updates; status notifications.

## Passenger App (Android/iOS)
_Status: **[Parity]** booking, live trip, payments, ratings; **[MVP]** authentication, booking request, live tracking shell; **[Future]** coupons, split fare, advanced support._
- Account:
  - Signup/login (email/phone/social), optional KYC; saved places; payment methods; devices.
- Booking:
  - Pickup/drop, favorites, multi-stop, schedule later, vehicle type, passenger count; price estimate; coupons; accessibility; notes.
- Matching:
  - Real-time driver search; offer timeouts; substitution rules; fallback.
- Trip:
  - Live tracking, ETA; call/chat with driver; share trip; add stops; cancel with rule-based fees.
- Payment:
  - Card/wallet/cash; tip; split fare; receipts; tax invoices.
- Ratings & Support:
  - Rate/review; report issues; live chat; refund requests.
- Notifications:
  - Push/SMS/email for key events (driver arrival, delays, receipts, promos).
- Settings:
  - Language, units, privacy, data sharing, VOIP preference.

## Driver App (Android/iOS)
_Status: **[Parity]** offline-aware dispatch workflow, shift management, Stripe payout hooks; **[MVP]** job acceptance, state sync, shift toggles; **[Future]** advanced earnings dashboards, delivery tooling._
- Onboarding:
  - Registration; document uploads; background checks; training; vehicle linking; approval.
- Availability:
  - Online/offline; shift management; breaks; GPS/battery health checks.
- Jobs:
  - Offer cards (fare/time/distance, pickup distance, surge); accept/decline; penalties; arrival flow; wait time start/stop; pickup verification (code/QR); destination updates.
- Delivery:
  - Pickup codes; photos; signatures; multiple packages; reattempt/return rules.
- Earnings:
  - Daily/weekly summaries; bonuses; tips; deductions; cash reconciliation.
- Messaging & Safety:
  - In-app chat with dispatcher/passenger; VOIP calls; panic button; speed alerts; unsafe areas.
- Documents:
  - Expiry reminders; re-uploads; approval statuses.
- Offline Mode (Detailed):
  - States: Connected, Weak, Offline, Reconnecting.
  - Local queue: offers, accepts, location updates, state changes with sequence IDs.
  - Sync: exponential backoff; deduplication; last-write-wins for transient state; server authoritative for monetary/signature/proofs.
  - Offline maps: tile caching; minimal routing hints; background sync when on Wi‑Fi.

## VOIP & CCTV
_Status: **[Future]** integrations retained in backlog until taxi parity stabilises._
- VOIP:
  - In-app calling: passenger↔driver, dispatcher↔driver; number masking; call recording (configurable); consent banners; SIP/WebRTC provider integration; PSTN fallback.
- CCTV:
  - In-vehicle camera integration; live view for alarms/events; motion/incident-triggered clips; short-term cloud storage; optional face blurring; strict access and retention policies.

## Authentication & Authorization
- Identity:
  - Email/phone/password, social SSO; optional enterprise SSO for owners; device binding.
- Roles:
  - Super Admin, Company Owner, Company Admin, Dispatcher, Driver, Passenger, Support.
- Access Control:
  - RBAC scoped by tenant; feature flags; least-privilege defaults; 2FA for privileged roles.
- Sessions:
  - OAuth2/OIDC; short-lived tokens with refresh; revocation and session lists.

## Localization & Regionalization
- Languages: multilingual UI and content; RTL support; locale-specific formats.
- Currency/Units: multi-currency display; FX rules; metric/imperial per tenant.
- Time Zones: store UTC; display local; robust scheduling across DST.

## Pricing & Tariffs
- Models:
  - Base + distance + time; minimum fare; zone-to-zone matrices; time-of-day/day-of-week; vehicle-based pricing; surge/dynamic; pooling discounts; waiting charges; add-ons (child seat, luggage, accessibility).
- Rules:
  - Rounding; min/max caps; cancellation windows/fees; tolls (pass-through or included); airport fees; extra stops.
- Promotions:
  - Fixed/percentage; min spend; new user/referral; eligibility by customer/merchant/vehicle; stackability; usage limits; schedule windows.

## Payments & Billing
- Methods:
  - Card, wallet, cash, invoice; tips; split fare; partial payments; SCA/3DS flows.
- Providers:
  - Pluggable gateways; tokenization; PCI scope minimization; retries/fallback routing.
- Wallet:
  - Top-ups; refunds; promotional credits; holds/authorizations; fraud checks.
- Invoices/Receipts:
  - Auto-generated; tax/VAT; PDFs; B2B monthly invoicing; line-item detail.
- Payouts:
  - Driver/merchant payouts (weekly/daily); thresholds; reversals; statements.
- Reconciliation:
  - Cash trips vs. company-owed; driver cash settlement workflows and audits.

## Notifications & Messaging
- Channels: Push, SMS, Email, in-app chat, IVR/VOIP.
- Templates: localized; variables; rate limits; transactional vs. promotional controls.
- Events: booking updates, arrival, delays, payment outcomes, KYC/doc expiry, support tickets, alarms.

## Maps & Geospatial
- Providers: configurable map SDKs; geocoding, routing, traffic-aware ETAs.
- Features: geofences; heatmaps; zone definitions; POIs; route deviation detection; snap-to-road for driver traces; map tile caching for offline.

## Ratings & Feedback
- Ratings: 1–5 stars; tags; free text; moderation and thresholds triggering interventions.
- Disputes: driver/passenger disputes; evidence handling (photos/logs); resolution workflows.

## Content & Support
- CMS: website pages, app content snippets, legal docs, announcements.
- Helpdesk: ticketing, SLAs, canned responses, internal notes, escalations, audit history.

## Security & Compliance
- Security: encryption in transit/at rest; key/secrets management; WAF; rate limiting; bot protection; device integrity signals; secure coding and dependency scanning.
- Compliance: GDPR/CCPA (consent, export/delete), PCI-DSS scope reduction, call recording consent, CCTV privacy.
- Auditing: immutable logs for sensitive actions; admin access tracking; tenant-level export.

## Performance & Availability
- Targets: p95 API < 300 ms for core endpoints; 99.9% uptime; real-time updates < 1 s.
- Scaling: horizontally scalable dispatch and websockets; queues for spikes; backpressure and circuit breakers.
- Observability: metrics, tracing, logs; SLO dashboards; alerting; replayable event logs.

## Data Model Overview (High-Level)
- Core Entities:
  - User (roles), Company, Driver, Vehicle, Device, Document, Shift
  - Trip (ride), DeliveryOrder (food/courier), Job (dispatch wrapper)
  - LocationUpdate (driver), Offer, Assignment, Tariff, Zone, POI
  - Payment, Invoice, WalletTransaction, Payout
  - Rating, Message, Notification, Alarm, SupportTicket
  - Merchant, MenuItem, Modifier, OrderItem, Package
- Relationships:
  - Company has many Drivers/Vehicles/Merchants/Zones/Tariffs.
  - Job links to Trip or DeliveryOrder; Offer/Assignment events attach to Job.
  - Payment/Invoice attach to Trip/DeliveryOrder; Payout to Driver/Merchant.
  - Ratings link to Trip/DeliveryOrder and users.

## Workflows & State Machines
- Ride Lifecycle:
  - Requested → Offered → Accepted → Driver En Route → Arrived → Passenger Onboard → In Trip → Completed → Paid → Closed.
  - Cancel flows: by passenger/driver/dispatch with reasons; dynamic fee rules.
- Delivery Lifecycle:
  - Created → Merchant Confirmed → Ready for Pickup → Assigned → Picked Up → Out for Delivery → Delivered → Proof Captured → Closed.
  - Failure: no-show, reattempt, return to merchant, partial delivery.
- Dispatch Flow:
  - Create job → auto-offer (radius/top‑N) → accept/timeout → escalate → manual assign → monitor → closure.
- Driver Onboarding:
  - Register → submit docs → background check → training → vehicle link → approve → activate.
- Payout Cycle:
  - Earnings accumulate → cash reconciliation → fees/tips applied → payout queued → sent → receipt.
- Promo Application:
  - Validate eligibility → apply at quote → lock at acceptance → finalize at payment.
- Cancellations/Refunds:
  - Compute fee/refund → wallet/card processing → notify stakeholders → audit.
- Offline Sync (Driver):
  - Sequence IDs; idempotent operations; retry/backoff; server authority on monetary events; conflict resolution strategies.

## APIs & Integrations
- REST (examples):
  - /v1/auth/*, /v1/companies/*, /v1/drivers/*, /v1/vehicles/*
  - /v1/zones/*, /v1/tariffs/*, /v1/promos/*
  - /v1/jobs/*, /v1/trips/*, /v1/deliveries/*
  - /v1/payments/*, /v1/wallet/*, /v1/payouts/*
  - /v1/notifications/*, /v1/messages/*, /v1/alarms/*
  - /v1/reports/*, /v1/merchants/*, /v1/menu/*, /v1/orders/*
- WebSockets:
  - Channels: dispatch, driver:<id>, passenger:<id>, company:<id>
  - Events: driver_location, offer_created, offer_timeout, assignment, job_update, alarm, chat_message
- Webhooks:
  - Payment success/failure, chargeback, KYC updates, driver doc expiry, alarm triggers
- Third‑party:
  - Maps/Geocoding, SMS/Email, Payments, VOIP/SIP/WebRTC, CCTV vendors, Identity verification

## Reporting & KPIs
- Rides/Deliveries: volume, on-time %, acceptance %, cancellations %, avg wait time, avg trip time, avg distance.
- Financials: GMV, net revenue, driver payouts, tips, commissions, refunds, chargebacks.
- Quality: ratings distribution, complaint rate, reassignments, response times.
- Operations: driver online hours, utilization, heatmaps, offer timeout rates.
- Exports: scheduled CSVs; BI API access; configurable retention.

## Acceptance Criteria (Selected)
- Booking: quote and confirm bookings under 10 seconds for common flows; schedules validate driver availability and avoid duplication.
- Dispatch: auto-offer assigns within SLA 95% of time; manual override always possible.
- Payments: card/cash/wallet; valid tax invoices; wallet balances cannot go negative without explicit credit.
- Driver App: handles 30 minutes offline preserving full job trace; reconciles on reconnect without double-charging or duplicate events.
- VOIP: call setup < 3 seconds; number masking; recordings stored per retention policy.
- CCTV: alarm-triggered clip accessible within 10 seconds; strict permission enforcement.

## Edge Cases
- Location jitter/spoofing: ignore improbable jumps; sensor fusion when available.
- Stalled jobs: auto-escalate to dispatcher after threshold.
- Race conditions: server enforces single assignment; idempotent write endpoints.
- Payments: holds/partial authorizations; retries and fallback providers.
- Surge spikes: cap surge factor; fallback prices if provider fails.
- Timezones/DST: store UTC; validate schedules; careful with transitions.
- POI restrictions: airport pickup zones and special rules.
- Offline acceptance when job already assigned: reject gracefully with clear messaging.

## Phased Delivery Plan
- MVP:
  - Rides: booking, dispatch, tracking, basic pricing, card/cash payments, ratings.
  - Driver/Passenger apps; Owner Panel essentials; basic reporting.
- V2:
  - Food/Courier; wallet; payouts; promotions; trip replay; advanced tariffs; multi-stop.
- V3:
  - VOIP/CCTV; offline map tiles; advanced analytics; B2B invoicing; enterprise SSO.

## Open Questions
- Initial launch markets/countries and compliance specifics per region?
- Preferred payment, SMS, VOIP providers by region?
- CCTV vendor(s) and supported camera models/integration method?
- Offline duration target and map SDK choice?
- Cash handling policies and liability distribution per tenant?
- Data retention durations for recordings, ride data, invoices?

## Glossary
- GMV: Gross Merchandise Value (total transaction volume before commissions/fees).
- SLA: Service Level Agreement (time-based operational targets).
- RBAC: Role-Based Access Control.
- SSO: Single Sign-On.
- SCA/3DS: Strong Customer Authentication / 3-D Secure.
- POI: Point of Interest (special zones or pickup points).
- PSTN: Public Switched Telephone Network (carrier voice fallback).
