# Copilot Progress Recap

## Implemented So Far
- Express server (`backend/server.js`) boots HTTP + Socket.IO, wires shared middlewares, and mounts dispatch/customer/driver namespaces for live coordination.
- Service layer drafts (`backend/services/jobService.js`, `backend/services/pricingService.js`, `backend/services/trackingService.js`) outline job lifecycle, pricing estimation, and driver location tracking responsibilities.
- Dispatch API router (`backend/routes/dispatch.js`) exposes initial endpoints for creating jobs, requesting estimates, updating status, and fetching dispatch views.
- React dispatch dashboard (`frontend/super-admin/src/components/DispatchDashboard.js`) connects to the dispatch namespace, renders live job/driver data, and calls placeholder REST endpoints for manual assignment and stats.
- Prisma schema (`backend/prisma/schema.prisma`) defines a comprehensive multi-tenant data model covering jobs, offers, assignments, payments, and supporting entities.
- Integration test scaffold (`backend/tests/dispatch.test.js`) sketches the happy-path flow the API should support once the missing pieces are in place.

## Critical Gaps & Breakages
1. **Prisma schema is out of sync with the services.**
   - `JobService` expects persisted pickup/dropoff coordinates, price estimates, `assignedDriverId`, and `estimatedArrival`, but the `Job` model only stores generic metadata (`backend/services/jobService.js:44-58`, `backend/prisma/schema.prisma:453-493`).
   - Offer creation writes `offerPrice`, yet the schema requires `estimatedFare`/`estimatedDuration` (`backend/services/jobService.js:82-94`, `backend/prisma/schema.prisma:702-719`).
   - Assignment creation omits the required `assignedBy` field and tries to store a non-existent `companyId` (`backend/services/jobService.js:223-231`, `backend/prisma/schema.prisma:695-720`).
   - Tracking service saves `jobId` on `location_updates`, but that column is not defined (`backend/services/trackingService.js:31-44`, `backend/prisma/schema.prisma:668-692`).

2. **Job creation omits critical data.**
   - The request payload collects addresses, geo points, and delivery metadata, yet `createJob` never stores them on the job record or linked delivery order (`backend/routes/dispatch.js:44-87`, `backend/services/jobService.js:39-64`). Downstream logic therefore receives `undefined` coordinates and prices.

3. **Dispatch endpoints referenced by UI/tests do not exist.**
   - The dashboard and tests call `/api/dispatch/dispatch/drivers`, `/api/dispatch/dispatch/assign`, and `/api/dispatch/tracking/:id`, but the router currently stops at `/dispatch/jobs` (`frontend/super-admin/src/components/DispatchDashboard.js:104-199`, `backend/tests/dispatch.test.js:152-224`, `backend/routes/dispatch.js:8-346`).

4. **Ride routes use mismatched column names.**
   - `/api/rides` attempts to write `pickupLocation`, `dropoffLocation`, and `specialRequests`, while the `Ride` model defines `pickup`, `destination`, and `requirements` instead (`backend/routes/rides.js:14-24`, `backend/prisma/schema.prisma:496-555`).

5. **Ancillary logic assumes data that is never seeded.**
   - Pricing relies on `Tariff` rows and zone polygons, but neither the seed script nor tests create them (`backend/services/pricingService.js:24-118`, `backend/prisma/seed.js`, `backend/tests/dispatch.test.js`). Without fixtures, `/dispatch/estimate` will fail in practice.

## Suggested Next Steps
1. **Decide on the source of truth for trip geometry & cost.** Extend `Job` (and possibly `DeliveryOrder`) with pickup/dropoff coordinates, addresses, price breakdowns, `assignedDriverId`, and ETA fields *or* refactor the services to read/write through related tables (e.g., `Ride`).
2. **Align service writes with the schema.** Rename `offerPrice` → `estimatedFare`, supply `assignedBy` when creating assignments, drop unused properties, and avoid writing to columns that do not exist.
3. **Deliver the missing dispatch endpoints.** Implement `/dispatch/drivers`, `/dispatch/assign`, `/dispatch/tracking/:jobId`, and any helper queries the front-end/tests expect. Reuse `TrackingService` where possible.
4. **Stabilise location tracking.** Either add a `jobId` column to `location_updates` or remove that write path, and ensure the job lookup includes the fields `TrackingService` needs (customer, driver contact info, pickup/dropoff coordinates).
5. **Seed realistic pricing data.** Insert at least one tariff and optional zones in `backend/prisma/seed.js` so `/dispatch/estimate` produces meaningful responses during local development.
6. **Add validation & error handling.** Reject malformed lat/lng payloads before they hit Prisma, and surface actionable errors to the dashboard.

## Open Questions for the Next Developer
- Should job-level pickup/dropoff data live on `Job`, `Ride`, or both? Align schema + services accordingly.
- Do we need separate flows for food delivery vs courier, or can one job pipeline cover all three service types?
- How should manual dispatch assignments identify the operator (`assignedBy`)? Decide whether to store the dispatcher’s user ID or a system marker.
- What metrics should populate the dashboard stats (`/api/reports/daily-stats`), and where will that data come from?

Use this checklist when you resume: start by fixing the schema/service drift, then unblock the missing API endpoints so the React dashboard and integration tests have something real to call.
