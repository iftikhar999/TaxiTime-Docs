# Dispatch Portal - System Architecture

## 📐 Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         DISPATCH PORTAL (Frontend)                       │
│                     React + Vite + TypeScript + Zustand                 │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                    ┌───────────────┴───────────────┐
                    │                               │
                    ▼                               ▼
        ┌─────────────────────┐         ┌─────────────────────┐
        │   REST API (Axios)  │         │  WebSocket (Socket.IO) │
        │   Port 3000/api     │         │   Port 3000/dispatch   │
        └─────────────────────┘         └─────────────────────┘
                    │                               │
                    └───────────────┬───────────────┘
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         BACKEND API (Node.js + Express)                  │
│                         Port 3000                                        │
│                                                                          │
│  ├── Routes                    ├── Services                             │
│  │   ├── /auth/login          │   ├── autoDispatchService ❌            │
│  │   ├── /rider/ride/request  │   ├── queueManagementService ❌         │
│  │   ├── /admin/driver/*      │   ├── fareCalculationService ❌         │
│  │   ├── /zones/*             │   ├── notificationService ⚠️            │
│  │   └── /tariffs/*           │   └── geocodingService ❌               │
│  │                             │                                         │
│  ├── Socket Namespaces         ├── Middleware                           │
│  │   ├── /dispatch ✅         │   ├── auth (JWT) ✅                    │
│  │   └── /driver ✅           │   └── roleCheck ✅                     │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                    ┌───────────────┴───────────────┐
                    ▼                               ▼
        ┌─────────────────────┐         ┌─────────────────────┐
        │   PostgreSQL DB     │         │  External APIs       │
        │   + PostGIS         │         │                      │
        │                     │         │  - Google Maps       │
        │  Tables:            │         │  - Stripe            │
        │  ├── users          │         │  - Push Notifications│
        │  ├── drivers        │         └─────────────────────┘
        │  ├── rides          │
        │  ├── zones          │
        │  ├── companies      │
        │  ├── tariffs        │
        │  └── ride_offers ❌ │
        └─────────────────────┘
```

---

## 🔄 Data Flow Diagrams

### 1. Job Creation Flow

```
Dispatcher                JobComposer              Store              Backend
    │                         │                      │                   │
    │ Fills form              │                      │                   │
    ├────────────────────────>│                      │                   │
    │                         │                      │                   │
    │ Clicks "Create"         │                      │                   │
    ├────────────────────────>│ createJob(data)      │                   │
    │                         ├─────────────────────>│                   │
    │                         │                      │ POST /rider/ride/ │
    │                         │                      │   request         │
    │                         │                      ├──────────────────>│
    │                         │                      │                   │
    │                         │                      │                   │ Validate
    │                         │                      │                   │ Save to DB
    │                         │                      │                   │ Trigger
    │                         │                      │                   │ Auto-Dispatch
    │                         │                      │                   ├────┐
    │                         │                      │                   │    │
    │                         │                      │                   │<───┘
    │                         │                      │  { job, reference }│
    │                         │                      │<──────────────────┤
    │                         │  Update jobs[]       │                   │
    │                         │<─────────────────────┤                   │
    │ Toast: "Job REF-123     │                      │                   │
    │  created!"              │                      │                   │
    │<────────────────────────┤                      │                   │
    │                         │                      │                   │
    │                         │                      │  Socket: ride_    │
    │                         │                      │  created          │
    │ Job appears in board    │                      │<──────────────────┤
    │<────────────────────────┴──────────────────────┘                   │
```

---

### 2. Auto-Dispatch Flow

```
Backend                AutoDispatchService     QueueService         Driver Mobile
    │                         │                      │                   │
    │ New job created         │                      │                   │
    ├────────────────────────>│ dispatchJob(jobId)   │                   │
    │                         │                      │                   │
    │                         │ Find zone            │                   │
    │                         ├──────────────────────>│                   │
    │                         │                      │                   │
    │                         │ Get queue            │                   │
    │                         │<──────────────────────┤                   │
    │                         │                      │                   │
    │                         │ Queue empty?         │                   │
    │                         ├──────┐               │                   │
    │                         │      │ Yes           │                   │
    │                         │<─────┘               │                   │
    │                         │                      │                   │
    │                         │ Search radius 1km    │                   │
    │                         ├───────────┐          │                   │
    │                         │           │ No drivers                   │
    │                         │<──────────┘          │                   │
    │                         │                      │                   │
    │                         │ Search radius 2km    │                   │
    │                         ├───────────┐          │                   │
    │                         │           │ Found!   │                   │
    │                         │<──────────┘          │                   │
    │                         │                      │                   │
    │                         │ assignJobToDriver()  │                   │
    │                         ├──────────────────────┤                   │
    │                         │                      │ Move to back      │
    │                         │                      │ of queue          │
    │                         │                      ├────────┐          │
    │                         │                      │<───────┘          │
    │ Update ride.status      │                      │                   │
    │ = 'OFFERED'             │                      │                   │
    │<────────────────────────┤                      │                   │
    │                         │                      │                   │
    │ Send push notification  │                      │                   │
    ├───────────────────────────────────────────────────────────────────>│
    │                         │                      │                   │
    │ Emit socket: ride_      │                      │                   │
    │ updated                 │                      │                   │
    ├────> Dispatch Portal    │                      │                   │
```

---

### 3. Real-Time Driver Position Update

```
Driver Mobile         Backend              DispatchStore         Map Component
    │                      │                     │                    │
    │ GPS location changed │                     │                    │
    ├─────────────────────>│                     │                    │
    │                      │ Update DB           │                    │
    │                      ├──────┐              │                    │
    │                      │      │              │                    │
    │                      │<─────┘              │                    │
    │                      │                     │                    │
    │                      │ Check zone change?  │                    │
    │                      ├──────┐              │                    │
    │                      │      │ Yes          │                    │
    │                      │<─────┘              │                    │
    │                      │                     │                    │
    │                      │ Update queue        │                    │
    │                      ├─────────────────────>│                   │
    │                      │                     │                    │
    │                      │ Socket: driver      │                    │
    │                      │ LocationUpdate      │                    │
    │                      ├─────────────────────>│                   │
    │                      │                     │ updateDriverPosition()
    │                      │                     ├───────────────────>│
    │                      │                     │                    │
    │                      │                     │  Marker moves      │
    │                      │                     │  on map            │
    │                      │                     │<───────────────────┤
```

---

## 🗄️ Database Schema (Key Tables)

### rides

```sql
CREATE TABLE rides (
  id UUID PRIMARY KEY,
  reference VARCHAR(20) UNIQUE,
  company_id UUID REFERENCES companies(id),
  customer_id UUID REFERENCES customers(id),
  driver_id UUID REFERENCES drivers(id),

  -- Locations
  pickup_address TEXT,
  pickup_latitude DECIMAL(10, 8),
  pickup_longitude DECIMAL(11, 8),
  dropoff_address TEXT,
  dropoff_latitude DECIMAL(10, 8),
  dropoff_longitude DECIMAL(11, 8),

  -- Status
  status VARCHAR(20), -- pending, sending, displayed, accepted, started, completed, etc.

  -- Scheduling
  scheduling_type VARCHAR(10), -- NOW, LATER
  scheduled_for TIMESTAMP,
  created_at TIMESTAMP DEFAULT NOW(),

  -- Requirements
  passenger_count INTEGER DEFAULT 1,
  baggage_count INTEGER DEFAULT 0,
  wheelchair_accessible BOOLEAN DEFAULT false,
  towing_required BOOLEAN DEFAULT false,
  notes TEXT,

  -- Pricing
  tariff_id UUID REFERENCES tariffs(id),
  vehicle_type_id UUID REFERENCES vehicle_types(id),
  estimated_fare DECIMAL(10, 2),
  final_fare DECIMAL(10, 2),

  -- Payment
  payment_method VARCHAR(20), -- CASH, CARD
  payment_status VARCHAR(20), -- PENDING, PAID, FAILED
  payment_intent_id VARCHAR(255), -- Stripe

  -- Timestamps
  offered_at TIMESTAMP,
  accepted_at TIMESTAMP,
  started_at TIMESTAMP,
  completed_at TIMESTAMP,
  cancelled_at TIMESTAMP
);
```

### zones

```sql
CREATE TABLE zones (
  id UUID PRIMARY KEY,
  company_id UUID REFERENCES companies(id),
  name VARCHAR(255),
  description TEXT,
  is_active BOOLEAN DEFAULT true,

  -- Queue (FIFO list of driver IDs)
  queue JSONB DEFAULT '[]'::jsonb,

  -- Polygon coordinates
  polygon JSONB, -- [{lat: 25.xxx, lng: 51.xxx}, ...]

  -- Or use PostGIS geometry
  -- polygon_geom GEOMETRY(POLYGON, 4326),

  created_at TIMESTAMP DEFAULT NOW()
);
```

### ride_offers (NEW TABLE NEEDED)

```sql
CREATE TABLE ride_offers (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  ride_id UUID NOT NULL REFERENCES rides(id) ON DELETE CASCADE,
  driver_id UUID NOT NULL REFERENCES drivers(id) ON DELETE CASCADE,

  offered_at TIMESTAMP NOT NULL DEFAULT NOW(),
  status VARCHAR(20) NOT NULL, -- OFFERED, ACCEPTED, REJECTED, TIMEOUT
  responded_at TIMESTAMP,

  rejection_reason VARCHAR(255),

  UNIQUE(ride_id, driver_id),
  INDEX idx_ride_offers_ride (ride_id),
  INDEX idx_ride_offers_driver (driver_id)
);
```

### companies (ADD COLUMNS)

```sql
ALTER TABLE companies
ADD COLUMN auto_dispatch_enabled BOOLEAN DEFAULT true,
ADD COLUMN dispatch_strategy VARCHAR(20) DEFAULT 'ZONE_QUEUE', -- ZONE_QUEUE, CLOSEST
ADD COLUMN max_dispatch_radius_km DECIMAL(5,2) DEFAULT 5.0,
ADD COLUMN auto_assign_timeout_seconds INTEGER DEFAULT 30;
```

---

## 🔌 Socket Event Specifications

### Events FROM Backend TO Dispatch Portal

| Event                  | Payload                                      | Trigger                     | Handler                           |
| ---------------------- | -------------------------------------------- | --------------------------- | --------------------------------- |
| `driverOnline`         | `{ driver: DriverObject }`                   | Driver app connects         | Add to driver list, refresh map   |
| `driverOffline`        | `{ driverId: string }`                       | Driver disconnects          | Remove from list and map          |
| `driverLocationUpdate` | `{ driverId, latitude, longitude, heading }` | GPS update (every 5-10 sec) | Move marker on map                |
| `driver:status:update` | `{ driverId, status, previousStatus }`       | Driver changes status       | Update badge color, refresh queue |
| `ride_created`         | `{ ride: RideObject }`                       | New ride created            | Add to job board                  |
| `ride_updated`         | `{ ride: RideObject }`                       | Status/driver changes       | Update job card                   |
| `job_completed`        | `{ jobId, driverId }`                        | Driver completes ride       | Move to FINISHED tab              |
| `meter:started`        | `{ rideId, startTime }`                      | Driver starts meter         | Show "Meter Running"              |
| `meter:update`         | `{ rideId, fare, distance, duration }`       | During ride (every 30s)     | Update live fare                  |
| `meter:stopped`        | `{ rideId, fare, distance, duration }`       | Driver stops meter          | Show final fare                   |
| `payment:collected`    | `{ rideId, method, amount }`                 | Payment complete            | Mark as PAID                      |
| `zone_queue_updated`   | `{ zoneId, queue: string[] }`                | Driver enters/exits zone    | Refresh zone panel                |

### Events FROM Dispatch Portal TO Backend

| Event                | Payload                 | Purpose               |
| -------------------- | ----------------------- | --------------------- |
| `dispatch:assignJob` | `{ jobId, driverId }`   | Manual assignment     |
| `dispatch:cancelJob` | `{ jobId, reason }`     | Cancel job            |
| `dispatch:message`   | `{ driverId, message }` | Send text to driver   |
| `dispatch:ping`      | Heartbeat               | Keep connection alive |

---

## 🧩 Frontend Component Hierarchy

```
App.tsx (Root)
├── SocketProvider ✅
│   └── (Manages WebSocket connection)
│
├── LoginForm ✅
│   └── (If not authenticated)
│
└── DispatchLayout ✅
    ├── Header ✅
    │   ├── Dispatcher Name
    │   ├── Company Badge
    │   └── Connection Status Indicator
    │
    ├── MainContent (Grid Layout)
    │   │
    │   ├── Left Column
    │   │   └── JobBoard ✅
    │   │       ├── Status Tabs
    │   │       └── JobCard[] (list)
    │   │
    │   ├── Center Column
    │   │   ├── DispatchMap ✅
    │   │   │   ├── TileLayer (OpenStreetMap)
    │   │   │   ├── DriverMarker[] (with status colors)
    │   │   │   ├── ZonePolygon[]
    │   │   │   └── RoutePolyline (selected job)
    │   │   │
    │   │   └── JobComposer ⚠️
    │   │       ├── AddressAutocomplete (pickup) ❌
    │   │       ├── AddressAutocomplete (dropoff) ❌
    │   │       ├── DateTimePicker (schedule) ❌
    │   │       ├── PassengerInputs ❌
    │   │       ├── RequirementsToggles ❌
    │   │       ├── VehicleTypeSelector ❌
    │   │       ├── TariffSelector ✅
    │   │       ├── FareEstimate ❌
    │   │       ├── PaymentMethodSelector ✅
    │   │       └── SubmitButton ✅
    │   │
    │   └── Bottom Panels (Split)
    │       ├── DriverStatusPanel ✅
    │       │   └── DriverCard[] (table rows)
    │       │
    │       └── ZoneQueuePanel ✅
    │           └── ZoneCard[] (with driver lists)
    │
    └── Toaster ❌ (react-hot-toast)
```

---

## 🔐 Security Considerations

### Authentication

- ✅ JWT tokens in localStorage
- ✅ Role-based access (DISPATCHER only)
- ✅ Automatic logout on token expiry
- ✅ Socket authentication via JWT

### Authorization

- Backend validates dispatcher role on all sensitive endpoints
- Socket rooms scoped to company (no cross-company access)
- Driver location updates only visible to same company

### Data Validation

- Input sanitization on all form fields
- Address validation against geocoding API
- Payment intent verification before charging

---

## 📊 Performance Targets

| Metric                 | Target       | Current Status              |
| ---------------------- | ------------ | --------------------------- |
| Initial page load      | < 2 seconds  | ⚠️ Not measured             |
| Job creation latency   | < 500ms      | ⚠️ Not measured             |
| Auto-dispatch time     | < 30 seconds | ❌ Not implemented          |
| Socket message lag     | < 100ms      | ✅ Real-time                |
| Map marker updates     | < 3 seconds  | ⚠️ Depends on GPS frequency |
| Concurrent dispatchers | 10+          | ⚠️ Not tested               |

---

## 🚀 Deployment Architecture

```
┌────────────────────────────────────────────┐
│          Load Balancer / Nginx             │
│          (SSL Termination)                 │
└────────────────────────────────────────────┘
                    │
        ┌───────────┴───────────┐
        ▼                       ▼
┌──────────────┐       ┌──────────────┐
│   Frontend   │       │   Backend    │
│   (Static)   │       │  (Node.js)   │
│              │       │              │
│  Vite Build  │       │  PM2 Cluster │
│  on CDN      │       │  4 instances │
└──────────────┘       └──────────────┘
                               │
                ┌──────────────┼──────────────┐
                ▼              ▼              ▼
        ┌──────────┐   ┌──────────┐  ┌──────────┐
        │PostgreSQL│   │  Redis   │  │Socket.IO │
        │   RDS    │   │ (Cache)  │  │ Adapter  │
        └──────────┘   └──────────┘  └──────────┘
```

### Environment Configuration

**Production**:

- Frontend: Vercel/Netlify or S3 + CloudFront
- Backend: AWS EC2 (t3.medium) or Elastic Beanstalk
- Database: AWS RDS PostgreSQL with PostGIS
- Redis: AWS ElastiCache (for Socket.IO sticky sessions)
- Monitoring: Datadog or New Relic

**Staging**:

- Same architecture, smaller instances
- Separate database
- Test Google Maps/Stripe keys

**Development**:

- Local Docker Compose
- Mock geocoding (no API charges)
- ngrok for mobile testing

---

## 📦 Technology Stack

### Frontend

- **Framework**: React 18.3
- **Build Tool**: Vite 5.4
- **Language**: TypeScript 5.x
- **State**: Zustand 5.0
- **Styling**: Tailwind CSS 3.4
- **Map**: React Leaflet 4.2.1
- **Icons**: Lucide React
- **HTTP**: Axios 1.7
- **WebSocket**: Socket.IO Client 4.8
- **Forms**: (Native + validation to be added)
- **Notifications**: react-hot-toast (to be added)
- **Date Picker**: react-datepicker (to be added)

### Backend

- **Runtime**: Node.js 20.x
- **Framework**: Express 4.x
- **Database**: PostgreSQL 15 + PostGIS
- **ORM**: Prisma 5.x
- **WebSocket**: Socket.IO 4.8
- **Auth**: JWT (jsonwebtoken)
- **Password**: bcryptjs
- **Payments**: Stripe SDK
- **Process Manager**: PM2

### External Services

- **Geocoding**: Google Maps API
- **Payments**: Stripe
- **Push Notifications**: Firebase Cloud Messaging (FCM)
- **Monitoring**: (TBD)

---

## 🔄 State Management Flow

```typescript
// Zustand Store Structure

interface DispatchState {
  // Core Data
  jobs: DispatchJob[]; // All rides
  drivers: DispatchDriver[]; // Online drivers
  zones: DispatchZone[]; // Active zones
  tariffs: Tariff[]; // Pricing tiers
  vehicleTypes: VehicleType[]; // Sedan, SUV, etc.
  activeCustomers: Customer[]; // Recent customers

  // UI State
  selectedJobId: string | null;
  selectedStatus: JobStatus;
  jobCounters: JobCounters; // Counts per tab
  loading: boolean;
  error: string | null;

  // User Context
  dispatcher: {
    id: string;
    name: string;
    email: string;
    companyId: string;
  };

  // Actions
  setJobs: (jobs: DispatchJob[]) => void;
  addJob: (job: DispatchJob) => void;
  updateJob: (job: Partial<DispatchJob>) => void;

  setDrivers: (drivers: DispatchDriver[]) => void;
  upsertDriver: (driver: DispatchDriver) => void;
  removeDriver: (driverId: string) => void;
  updateDriverPosition: (driverId, position) => void;
  updateDriverStatus: (driverId, status) => void;

  setZones: (zones: DispatchZone[]) => void;
  updateZoneQueue: (zoneId, queue) => void;

  createJob: (data: CreateJobDTO) => Promise<DispatchJob>;
  assignJob: (jobId, driverId) => Promise<void>;
  cancelJob: (jobId, reason) => Promise<void>;

  fetchJobs: () => Promise<void>;
  fetchDrivers: () => Promise<void>;
  fetchZones: () => Promise<void>;
  fetchTariffs: () => Promise<void>;
  fetchJobCounters: () => Promise<void>;
}
```

---

**Last Updated**: October 14, 2025  
**Version**: 1.0
