# Version 0 Architecture Reference

## Overview
This document captures the complete architecture of Version 0 (OldProject) to maintain compatibility and feature parity in Version 1.

## Backend Core Architecture

### Server Foundation
- **OldProject/backend/server.js**: HTTP server on configurable PORT with WebSocket attachment
- **Driver Location Simulation**: Approved drivers get random lat/long near Doha (±100-200m perturbation)
- **Status Randomization**: Cycles through available/away/onRide/offline for testing
- **Graceful Shutdown**: SIGTERM handler clears intervals and closes HTTP listener

### Application Structure
- **OldProject/backend/src/app.js**: Main Express app assembly
  - CORS: Pinned to `process.env.FRONTEND_URL` or `http://localhost:5173`
  - Headers: Content-Type, Authorization allowed
  - Routes: All API traffic under `/api` namespace
  - Health: `/serverstatus` returns running + ISO timestamp
  - WebSocket: `/realtime` for protocol upgrade

## Routing & Access Control

### Route Organization
- **OldProject/backend/src/routes/index.js**: Feature router aggregation
  - Admin auth (`/admin/auth`)
  - Driver management (`/admin/driver`) 
  - Zone creation (`/admin/zones`)
  - Customer, driver, vendor authentication
  - Ride flows, vehicle inventory, tariff catalogues

### Admin Routes
- **OldProject/backend/src/routes/adminRoutes.js**: 
  - Admin signup/login with JWT protection
  - Driver management: createUser, getUsers, getOnlineDrivers, deleteUser, updateUser
  - All handlers expect `req.user` from auth middleware

### Rider Routes  
- **OldProject/backend/src/routes/riderRoute.js**:
  - Standard guard pattern with `isAuthenticated` middleware
  - Payment intents: create-payment-intent, create-nfc-payment-intent, scan-create-payment-intent
  - Ride lifecycle: request, assignJobToDriver, changeRideStatus, cancelJob

## Controllers & Business Logic

### Admin & Driver Management
- **OldProject/backend/src/controllers/admin/driverController.js**:
  - Account provisioning with name, email, password, phoneNumber, role validation
  - Roles: driver, dispatcher, admin only
  - Duplicate prevention on email/phone
  - bcrypt password hashing
  - Auto-creates Driver record when role === 'driver'
  - License number/expiry mandatory for drivers
  - Association guards to prevent duplicate binding

### Ride Lifecycle & Payments
- **OldProject/backend/src/controllers/ride/RideController.js**:
  - Stripe integration (test secret key)
  - Relations: Ride ↔ Driver ↔ User ↔ Vehicle ↔ VehicleType ↔ DriverVehicleOnboard
  - Payment intents with automatic_payment_methods enabled
  - Currency normalized to NZD
  - Stripe Customer creation/retrieval
  - Ephemeral keys locked to API version 2023-10-16
  - Ownership validation before mutations
  - TERMINAL_STATUSES: finished/cancelled/noShow/recalled/rejected
  - WebSocket broadcasts after persistence

## Data Layer & Validation

### Validation Framework
- **OldProject/backend/src/utils/validators.js**:
  - Express-validator chains for vehicle CRUD
  - Enum constraints: vehicle type, ride type, class, fuel, transmission, ownership, status
  - UUID enforcement for foreign keys
  - validateRideOwnership/validateDriverOwnership helpers

### Data Models
- **Sequelize Models**: User, Driver, Ride, Vehicle, VehicleType, Zone
  - JSON fields for insurance documents
  - PostGIS Point for currentLocation
  - Full association mapping
- **Prisma Schema**: Parallel PostgreSQL schema with enums for Role, RideStatus
- **Dual ORM**: Sequelize + Prisma coexistence

## Real-Time Infrastructure

### WebSocket Service
- **OldProject/backend/src/services/RealTimeService.js**:
  - JWT authentication for connections
  - Duplicate login handling (closes older socket)
  - activeConnections keyed by user.id
  - Broadcast targeting: everyone or role-filtered
  - Message types: driver_location_update, driver_status_change, job_status_update, job_update
  - Tariff/job metadata persistence
  - Memory management via connection pruning

## Frontend Applications

### Admin Dispatch Web App
- **Stack**: Vite + React + Material Tailwind
- **Core Features**:
  - Dispatch dashboard with job status buckets (Unassigned, Offer, Assign, Active, Finished)
  - Driver cards with real-time status
  - Google Maps overlay for telemetry
  - CreateJobPanel with pickup/dropoff validation
  - Stripe card capture integration
  - WebSocket subscription hooks (useDispatchData)

### Driver Mobile App
- **Stack**: React Native
- **Provider Chain**: Stripe → TarrifProvider → ShiftProvider → WebSocketProvider → JobProvider
- **Key Features**:
  - KeepAwake activation
  - NetInfo connectivity monitoring
  - AsyncStorage persistence for offline capability
  - Shift management with start/end timestamps
  - Tariff selection and zone detection
  - Job state management via Zustand
  - Background services integration
  - Firebase auth/database/messaging
  - Audio notifications for job offers

### Context Management
- **ShiftContext**: Shift metadata, driver profile, vehicle list, timestamps
- **TarrifContext**: Zone detection, tariff selection, change history auditing
- **WebSocketContext**: Socket connection bridging with job store
- **JobStore**: Current job, status, offline message queuing, state recovery

## Operational Requirements

### Testing Strategy
- **Unit Tests**: backend/tests, admin dispatch, driver app
- **Integration Tests**: API + WebSocket orchestration
- **E2E Placeholders**: Full user journey validation
- **Test Plan**: Documented coverage matrix and execution instructions

### Deployment Scripts
- **Shell Utilities**: integration-test.sh, load-test.sh, run-all-tests.sh, start-all.sh
- **Multi-service orchestration**
- **Regression check automation**

## Key Patterns for Version 1

### Data Contracts
- Maintain status/tariff/zone/driverStatus naming conventions
- Preserve enum values across backend schema
- Keep association patterns (User ↔ Driver ↔ Vehicle relationships)

### Authentication Flow
- JWT-based with role verification
- Ownership validation before sensitive operations
- WebSocket authentication via token

### Real-Time Architecture
- Event-driven workflow on WebSockets
- Offline capability with message queuing
- State recovery from AsyncStorage/localStorage

### Payment Integration
- Stripe test mode with NZD currency
- Customer lifecycle management
- Multiple payment methods (card, NFC, scan)

### Validation Strategy
- Express-validator for input validation
- Context-aware permission checks
- Enum constraint enforcement

## Migration Considerations

1. **Database**: Consolidate Sequelize/Prisma to single ORM
2. **Real-Time**: Maintain WebSocket patterns but consider Socket.io migration
3. **Mobile**: Keep AsyncStorage patterns for offline resilience
4. **Admin UI**: Preserve dispatch status buckets and Google Maps integration
5. **Testing**: Maintain integration test discipline for ride lifecycle validation

This architecture serves as the foundation for building comprehensive platform management features in Version 1.