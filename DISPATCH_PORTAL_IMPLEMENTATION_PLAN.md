# Dispatch Portal - Complete Implementation Plan

## Document Version: 1.0

**Date**: October 14, 2025  
**Status**: Implementation Roadmap

---

## Executive Summary

This document provides a comprehensive implementation plan for the new Dispatch Portal, consolidating all requirements from the legacy v0 build and mapping them against the current state of the codebase. The portal will serve as the central command center for dispatchers to manage real-time taxi operations.

---

## Current Implementation Status

### ✅ Completed Components

1. **Authentication & Access Control**

   - ✅ Login via POST /auth/login
   - ✅ DISPATCHER role validation
   - ✅ Session token persistence in localStorage
   - ✅ Access restriction UI for non-dispatchers
   - ✅ Logout clears tokens

2. **Application Shell**

   - ✅ Single-page app on port 3005
   - ✅ Light professional theme (recently updated)
   - ✅ Header with dispatcher identity
   - ✅ Responsive layout structure
   - ✅ Tailwind CSS styling

3. **State Management (Zustand)**

   - ✅ Core store structure defined
   - ✅ Jobs, drivers, zones, tariffs state
   - ✅ Job counters tracking
   - ✅ Dispatcher context
   - ✅ Individual selector pattern (no infinite loops)

4. **Data Transport Layer**

   - ✅ Axios API wrapper with auth token
   - ✅ Socket.IO connection to /dispatch namespace
   - ✅ REST endpoints mapped (AdminUser, RideManagement, etc.)
   - ✅ WebSocket provider with automatic reconnection

5. **UI Components**
   - ✅ JobBoard with status tabs
   - ✅ DriverStatusPanel with online drivers
   - ✅ ZoneQueuePanel with FIFO display
   - ✅ DispatchMap with React Leaflet
   - ✅ DispatchLayout with responsive panels
   - ✅ LoginForm with demo credentials

---

## 🚧 Gaps & Missing Features

### Priority 1: Critical Business Logic

#### 1.1 Job Creation Form - INCOMPLETE ⚠️

**Location**: `/frontend/dispatch/src/components/jobs/JobComposer.tsx`

**Current State**:

- Basic form structure exists
- Simple text inputs for addresses
- Minimal fields collected

**Missing Features**:

```typescript
// Required additions to JobComposer:
- Address autocomplete/geocoding integration
- Scheduling options (Now vs Later with date/time picker)
- Multiple passenger count input
- Baggage count input
- Wheelchair accessibility toggle
- Towing requirement toggle
- Special notes textarea (already exists ✅)
- Vehicle type multi-select support
- Stripe payment intent integration for card payments
- Real-time fare estimation based on:
  * Distance calculation
  * Selected tariff
  * Vehicle type
  * Time of day (if dynamic pricing)
- Customer search/autocomplete from existing database
- Quick assignment dropdown (partially exists ✅)
```

**API Integration Needed**:

```javascript
// POST /api/rider/ride/request - Full payload structure:
{
  pickupLocation: {
    address: string,
    latitude: number,
    longitude: number
  },
  dropoffLocation: {
    address: string,
    latitude: number,
    longitude: number
  },
  scheduledFor: string | null, // ISO timestamp if "Later"
  schedulingType: 'NOW' | 'LATER',
  passenger: {
    name: string,
    phone: string,
    customerId?: string // If existing customer
  },
  vehicleTypeId: string,
  tariffId: string,
  paymentMethod: 'CASH' | 'CARD',
  paymentIntentId?: string, // For card payments
  requirements: {
    passengerCount: number,
    baggageCount: number,
    wheelchairAccessible: boolean,
    towingRequired: boolean,
    notes?: string
  },
  quickAssignDriverId?: string // Optional manual assignment
}
```

#### 1.2 Auto-Dispatch Service - NOT IMPLEMENTED ❌

**Location**: `NEW FILE NEEDED` - `/backend/services/autoDispatchService.js`

**Requirements**:

```javascript
// Core auto-dispatch logic to implement:

class AutoDispatchService {
  async dispatchJob(jobId) {
    // 1. Check company.autoDispatchEnabled setting
    const company = await prisma.company.findUnique({
      where: { id: job.companyId },
      select: { autoDispatchEnabled: true },
    });

    if (!company.autoDispatchEnabled) {
      return { success: false, reason: "Auto-dispatch disabled" };
    }

    // 2. Get pickup coordinates
    const { latitude, longitude } = job.pickupLocation;

    // 3. Zone-based queue attempt
    const zone = await this.findZoneContainingPoint(latitude, longitude);
    if (zone && zone.queue?.length > 0) {
      const driver = await this.getNextAvailableDriverFromQueue(zone.queue);
      if (driver) {
        return await this.assignJobToDriver(jobId, driver.id);
      }
    }

    // 4. Progressive radius search (1km, 2km, 3km, 4km, 5km)
    for (const radius of [1000, 2000, 3000, 4000, 5000]) {
      const nearbyDrivers = await this.findAvailableDriversWithinRadius(
        latitude,
        longitude,
        radius,
        job.vehicleTypeId
      );

      if (nearbyDrivers.length > 0) {
        // Select closest driver
        const closestDriver = nearbyDrivers[0];
        return await this.assignJobToDriver(jobId, closestDriver.id);
      }
    }

    // 5. No driver found - leave in UNASSIGNED
    return { success: false, reason: "No available drivers within 5km" };
  }

  async findZoneContainingPoint(lat, lng) {
    // Point-in-polygon check using PostGIS or JS library
    const zones = await prisma.zone.findMany({
      where: { isActive: true },
      include: { polygon: true },
    });

    for (const zone of zones) {
      if (this.isPointInPolygon([lng, lat], zone.polygon)) {
        return zone;
      }
    }
    return null;
  }

  async getNextAvailableDriverFromQueue(queue) {
    // FIFO: Get first driver with status AVAILABLE
    for (const driverId of queue) {
      const driver = await prisma.driver.findUnique({
        where: { id: driverId },
        include: { user: true },
      });

      if (driver && driver.user.status === "AVAILABLE") {
        return driver;
      }
    }
    return null;
  }

  async findAvailableDriversWithinRadius(
    lat,
    lng,
    radiusMeters,
    vehicleTypeId
  ) {
    // Use PostGIS ST_Distance_Sphere or similar
    // Filter by:
    // - status = AVAILABLE
    // - vehicle.typeId = vehicleTypeId (if specified)
    // - currentLocation within radius
    // Order by distance ASC
    return await prisma.$queryRaw`
      SELECT d.*, 
        ST_Distance_Sphere(
          ST_MakePoint(d.current_longitude, d.current_latitude),
          ST_MakePoint(${lng}, ${lat})
        ) as distance
      FROM drivers d
      INNER JOIN users u ON d.user_id = u.id
      WHERE u.status = 'AVAILABLE'
        AND u.is_active = true
        AND d.current_latitude IS NOT NULL
        AND d.current_longitude IS NOT NULL
        AND ST_Distance_Sphere(
          ST_MakePoint(d.current_longitude, d.current_latitude),
          ST_MakePoint(${lng}, ${lat})
        ) <= ${radiusMeters}
      ORDER BY distance ASC
    `;
  }

  async assignJobToDriver(jobId, driverId) {
    // Update ride record
    const ride = await prisma.ride.update({
      where: { id: jobId },
      data: {
        driverId,
        status: "OFFERED", // or 'SENDING'
        offeredAt: new Date(),
      },
    });

    // Send push notification to driver
    await notificationService.sendToDriver(driverId, {
      type: "NEW_RIDE_OFFER",
      rideId: jobId,
      pickupAddress: ride.pickupAddress,
      eta: "2 min",
    });

    // Emit socket event to dispatch room
    io.to(`dispatch_${ride.companyId}`).emit("ride_updated", {
      rideId: jobId,
      status: "OFFERED",
      driverId,
    });

    // Move driver to back of queue
    await this.moveDriverToBackOfQueue(driverId);

    return { success: true, driverId };
  }

  async handleDriverRejection(jobId, driverId) {
    // Remove driver from consideration for this job
    await prisma.rideOffer.update({
      where: { rideId_driverId: { rideId: jobId, driverId } },
      data: { status: "REJECTED" },
    });

    // Retry auto-dispatch with remaining drivers
    return await this.dispatchJob(jobId);
  }
}
```

**Database Changes Needed**:

```sql
-- Add auto-dispatch settings to company table
ALTER TABLE companies
ADD COLUMN auto_dispatch_enabled BOOLEAN DEFAULT true,
ADD COLUMN dispatch_strategy VARCHAR(20) DEFAULT 'ZONE_QUEUE', -- 'ZONE_QUEUE' or 'CLOSEST'
ADD COLUMN max_dispatch_radius_km DECIMAL(5,2) DEFAULT 5.0;

-- Track ride offers and rejections
CREATE TABLE ride_offers (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  ride_id UUID NOT NULL REFERENCES rides(id),
  driver_id UUID NOT NULL REFERENCES drivers(id),
  offered_at TIMESTAMP NOT NULL DEFAULT NOW(),
  status VARCHAR(20) NOT NULL, -- 'OFFERED', 'ACCEPTED', 'REJECTED', 'TIMEOUT'
  responded_at TIMESTAMP,
  UNIQUE(ride_id, driver_id)
);

-- Zone queue tracking
ALTER TABLE zones
ADD COLUMN queue JSONB DEFAULT '[]'::jsonb;
```

#### 1.3 Real-Time Socket Event Handlers - PARTIAL ⚠️

**Location**: `/frontend/dispatch/src/hooks/useDispatchController.ts`

**Current State**:

- Socket connection established ✅
- Basic event listening structure ✅

**Missing Event Handlers**:

```typescript
// Add to useDispatchController.ts:

const socketEvents = {
  // Driver events
  driverOnline: (data: any) => {
    console.log("[Socket] Driver online", data);
    const driver = mapDriver(data.driver);
    upsertDriver(driver);
    // Refresh full driver list to ensure sync
    fetchDrivers();
  },

  driverOffline: (data: any) => {
    console.log("[Socket] Driver offline", data);
    const driverId = data.driverId || data.driver?.id;
    removeDriver(driverId);
  },

  driverLocationUpdate: (data: any) => {
    // Update driver marker on map in real-time
    updateDriverPosition(data.driverId, {
      latitude: data.latitude,
      longitude: data.longitude,
      heading: data.heading,
    });

    // Check if driver entered/left a zone
    checkZoneMembership(data.driverId, data.latitude, data.longitude);
  },

  "driver:status:update": (data: any) => {
    console.log("[Socket] Driver status changed", data);
    updateDriverStatus(data.driverId, data.status);

    // Update queue if status changed to/from AVAILABLE
    if (data.status === "AVAILABLE" || data.previousStatus === "AVAILABLE") {
      refreshZoneQueues();
    }
  },

  // Ride/Job events
  ride_created: (data: any) => {
    console.log("[Socket] New ride created", data);
    const job = mapJob(data.ride);
    addJob(job);
    updateJobCounters();

    // If auto-dispatch enabled, backend will handle automatically
    // Just update UI to show "Dispatching..." status
  },

  ride_updated: (data: any) => {
    console.log("[Socket] Ride updated", data);
    const job = mapJob(data.ride);
    updateJob(job);

    // Update driver if assignment changed
    if (data.ride.driverId) {
      updateDriverCurrentJob(data.ride.driverId, data.ride.id);
    }
  },

  job_completed: (data: any) => {
    console.log("[Socket] Job completed", data);
    updateJob({ id: data.jobId, status: "FINISHED" });
    updateJobCounters();

    // Free up driver
    if (data.driverId) {
      updateDriverStatus(data.driverId, "AVAILABLE");
      updateDriverCurrentJob(data.driverId, null);
    }
  },

  // Meter events
  "meter:started": (data: any) => {
    console.log("[Socket] Meter started", data);
    updateJob({
      id: data.rideId,
      status: "ACTIVE",
      meterStarted: true,
      fareRunning: true,
    });
  },

  "meter:update": (data: any) => {
    // Real-time fare updates
    updateJobFare(data.rideId, {
      currentFare: data.fare,
      distance: data.distance,
      duration: data.duration,
    });
  },

  "meter:stopped": (data: any) => {
    console.log("[Socket] Meter stopped", data);
    updateJobFare(data.rideId, {
      finalFare: data.fare,
      distance: data.distance,
      duration: data.duration,
      meterStopped: true,
    });
  },

  "payment:collected": (data: any) => {
    console.log("[Socket] Payment collected", data);
    updateJob({
      id: data.rideId,
      paymentStatus: "PAID",
      paymentMethod: data.method,
      finalFare: data.amount,
    });
  },
};

// Register all handlers on socket connection
useEffect(() => {
  if (!socket || !connected) return;

  Object.entries(socketEvents).forEach(([event, handler]) => {
    socket.on(event, handler);
  });

  return () => {
    Object.keys(socketEvents).forEach((event) => {
      socket.off(event);
    });
  };
}, [socket, connected]);
```

#### 1.4 Queue Management Logic - NOT IMPLEMENTED ❌

**Location**: `NEW FILE NEEDED` - `/backend/services/queueManagementService.js`

```javascript
class QueueManagementService {
  async addDriverToZoneQueue(driverId, zoneId) {
    const zone = await prisma.zone.findUnique({
      where: { id: zoneId },
    });

    let queue = zone.queue || [];

    // Remove driver if already in queue (prevent duplicates)
    queue = queue.filter((id) => id !== driverId);

    // Add to back of queue
    queue.push(driverId);

    await prisma.zone.update({
      where: { id: zoneId },
      data: { queue },
    });

    // Emit update to dispatch portal
    io.to(`dispatch_${zone.companyId}`).emit("zone_queue_updated", {
      zoneId,
      queue,
    });
  }

  async removeDriverFromAllQueues(driverId) {
    const zones = await prisma.zone.findMany({
      where: {
        queue: {
          path: "$",
          array_contains: driverId,
        },
      },
    });

    for (const zone of zones) {
      let queue = zone.queue.filter((id) => id !== driverId);
      await prisma.zone.update({
        where: { id: zone.id },
        data: { queue },
      });
    }
  }

  async moveDriverToBackOfQueue(driverId) {
    // Called after driver accepts/rejects a job
    const driver = await prisma.driver.findUnique({
      where: { id: driverId },
      include: { currentZone: true },
    });

    if (driver.currentZoneId) {
      await this.removeDriverFromAllQueues(driverId);
      await this.addDriverToZoneQueue(driverId, driver.currentZoneId);
    }
  }

  async updateDriverZoneMembership(driverId, latitude, longitude) {
    // Check which zone contains this point
    const newZone = await this.findZoneContainingPoint(latitude, longitude);

    const driver = await prisma.driver.findUnique({
      where: { id: driverId },
    });

    // Zone changed
    if (driver.currentZoneId !== newZone?.id) {
      // Remove from old queue
      if (driver.currentZoneId) {
        await this.removeDriverFromAllQueues(driverId);
      }

      // Add to new queue
      if (newZone && driver.user.status === "AVAILABLE") {
        await this.addDriverToZoneQueue(driverId, newZone.id);
      }

      // Update driver's current zone
      await prisma.driver.update({
        where: { id: driverId },
        data: { currentZoneId: newZone?.id },
      });
    }
  }
}
```

---

### Priority 2: Enhanced Features

#### 2.1 Address Geocoding Integration

**Provider Options**: Google Maps API, Mapbox, Nominatim (OSM)

**Implementation**:

```typescript
// frontend/dispatch/src/services/geocodingService.ts

import axios from "axios";

const GOOGLE_MAPS_API_KEY = import.meta.env.VITE_GOOGLE_MAPS_API_KEY;

export const geocodingService = {
  async searchAddress(query: string) {
    const response = await axios.get(
      "https://maps.googleapis.com/maps/api/place/autocomplete/json",
      {
        params: {
          input: query,
          key: GOOGLE_MAPS_API_KEY,
          components: "country:qa", // Restrict to Qatar
        },
      }
    );
    return response.data.predictions;
  },

  async getPlaceDetails(placeId: string) {
    const response = await axios.get(
      "https://maps.googleapis.com/maps/api/place/details/json",
      {
        params: {
          place_id: placeId,
          key: GOOGLE_MAPS_API_KEY,
          fields: "formatted_address,geometry",
        },
      }
    );

    const place = response.data.result;
    return {
      address: place.formatted_address,
      latitude: place.geometry.location.lat,
      longitude: place.geometry.location.lng,
    };
  },

  async calculateDistance(
    origin: { lat: number; lng: number },
    destination: { lat: number; lng: number }
  ) {
    const response = await axios.get(
      "https://maps.googleapis.com/maps/api/distancematrix/json",
      {
        params: {
          origins: `${origin.lat},${origin.lng}`,
          destinations: `${destination.lat},${destination.lng}`,
          key: GOOGLE_MAPS_API_KEY,
        },
      }
    );

    const element = response.data.rows[0].elements[0];
    return {
      distanceMeters: element.distance.value,
      distanceText: element.distance.text,
      durationSeconds: element.duration.value,
      durationText: element.duration.text,
    };
  },

  async estimateFare(
    pickupLat: number,
    pickupLng: number,
    dropoffLat: number,
    dropoffLng: number,
    tariffId: string
  ) {
    // Call backend endpoint that calculates fare based on:
    // - Distance from Google Maps
    // - Tariff rates
    // - Time of day multipliers
    const response = await axios.post("/api/rides/estimate-fare", {
      pickupLocation: { latitude: pickupLat, longitude: pickupLng },
      dropoffLocation: { latitude: dropoffLat, longitude: dropoffLng },
      tariffId,
    });

    return response.data;
  },
};
```

**JobComposer Enhancement**:

```typescript
// Add autocomplete component
import { Combobox } from "@headlessui/react";

const [addressSuggestions, setAddressSuggestions] = useState([]);
const [isSearching, setIsSearching] = useState(false);

const handleAddressSearch = async (
  query: string,
  field: "pickup" | "dropoff"
) => {
  if (query.length < 3) return;

  setIsSearching(true);
  const suggestions = await geocodingService.searchAddress(query);
  setAddressSuggestions(suggestions);
  setIsSearching(false);
};

const handleAddressSelect = async (
  placeId: string,
  field: "pickup" | "dropoff"
) => {
  const details = await geocodingService.getPlaceDetails(placeId);

  setForm((prev) => ({
    ...prev,
    [`${field}Address`]: details.address,
    [`${field}Location`]: {
      latitude: details.latitude,
      longitude: details.longitude,
    },
  }));

  // Calculate fare estimate if both addresses selected
  if (form.pickupLocation && form.dropoffLocation && form.tariffId) {
    calculateFareEstimate();
  }
};
```

#### 2.2 Customer Search/Management

```typescript
// Add customer autocomplete to JobComposer

const [customerSuggestions, setCustomerSuggestions] = useState([]);

const searchCustomers = async (query: string) => {
  if (query.length < 2) return;

  const response = await api.get("/api/customers/search", {
    params: { q: query },
  });

  setCustomerSuggestions(response.data);
};

const selectCustomer = (customer: any) => {
  setForm((prev) => ({
    ...prev,
    customerId: customer.id,
    passengerName: customer.name,
    phone: customer.phone,
    // Pre-fill saved addresses if available
    pickupAddress: customer.defaultPickupAddress || "",
    pickupLocation: customer.defaultPickupLocation || null,
  }));
};
```

#### 2.3 Multi-Vehicle Dispatch

```typescript
// Support creating rides for multiple vehicles at once

const [vehicleQuantity, setVehicleQuantity] = useState(1);

const handleSubmit = async () => {
  if (vehicleQuantity === 1) {
    // Single ride creation (existing logic)
    await createJob(formData);
  } else {
    // Create multiple rides
    const promises = Array.from({ length: vehicleQuantity }).map(() =>
      api.post("/api/rider/ride/request", formData)
    );

    await Promise.all(promises);

    toast.success(`${vehicleQuantity} rides created successfully`);
  }
};
```

#### 2.4 Stripe Payment Integration

```typescript
// For card payment jobs

import { loadStripe } from "@stripe/stripe-js";

const stripePromise = loadStripe(import.meta.env.VITE_STRIPE_PUBLIC_KEY);

const handleCardPayment = async () => {
  if (form.paymentMethod !== "card") return null;

  // Create payment intent on backend
  const response = await api.post("/api/payments/create-intent", {
    amount: estimatedFare.total,
    currency: "qar",
    customerId: form.customerId,
  });

  const { clientSecret } = response.data;

  // Return payment intent ID to include in ride creation
  return {
    paymentIntentId: response.data.id,
    clientSecret,
  };
};
```

---

### Priority 3: Polish & UX

#### 3.1 Toast Notifications

**Library**: `react-hot-toast` or `sonner`

```typescript
// Add to main App.tsx
import { Toaster } from "react-hot-toast";

// In store actions:
const createJob = async (data: any) => {
  try {
    setLoading(true);
    const response = await api.post("/api/rider/ride/request", data);

    toast.success(`Job ${response.data.reference} created!`, {
      icon: "✅",
      duration: 4000,
    });

    // Refresh data
    fetchJobs();
    updateJobCounters();
  } catch (error) {
    toast.error("Failed to create job: " + error.message, {
      icon: "❌",
      duration: 6000,
    });
    throw error;
  } finally {
    setLoading(false);
  }
};
```

#### 3.2 Loading States & Spinners

```typescript
// Add skeleton loaders for initial data fetch

{
  loading ? (
    <div className="space-y-3">
      {[1, 2, 3].map((i) => (
        <div key={i} className="h-24 animate-pulse rounded-lg bg-slate-200" />
      ))}
    </div>
  ) : (
    <JobList jobs={jobs} />
  );
}
```

#### 3.3 Empty States

```typescript
// JobBoard.tsx
{
  filteredJobs.length === 0 && (
    <div className="flex flex-col items-center justify-center py-12 text-center">
      <InboxIcon className="h-12 w-12 text-slate-400" />
      <h3 className="mt-4 text-sm font-semibold text-slate-900">
        No {selectedStatus.toLowerCase()} jobs
      </h3>
      <p className="mt-1 text-sm text-slate-600">
        {selectedStatus === "UNASSIGNED"
          ? "Create a new job to get started"
          : `Switch to another tab to see ${selectedStatus.toLowerCase()} jobs`}
      </p>
    </div>
  );
}
```

#### 3.4 Connection Status Indicator

```typescript
// Add to DispatchLayout header

const { connected } = useDispatchSocket();

<div className="flex items-center gap-2">
  <div
    className={`h-2 w-2 rounded-full ${
      connected ? "bg-emerald-500" : "bg-rose-500"
    }`}
  />
  <span className="text-xs text-slate-600">
    {connected ? "Connected" : "Disconnected"}
  </span>
</div>;
```

---

## Backend API Endpoints Required

### New Endpoints to Create:

1. **POST /api/rides/estimate-fare**
   - Calculate fare estimate based on distance and tariff
2. **POST /api/dispatch/auto-dispatch/:rideId**
   - Manually trigger auto-dispatch for a job
3. **GET /api/customers/search?q={query}**
   - Search customers by name/phone
4. **POST /api/payments/create-intent**
   - Create Stripe payment intent for card payments
5. **GET /api/dispatch/counters**
   - Get job counts by status (may already exist)
6. **PUT /api/dispatch/zones/:zoneId/queue**
   - Manually reorder zone queue
7. **POST /api/dispatch/jobs/:jobId/reassign**
   - Manually reassign job to different driver

### Existing Endpoints to Enhance:

1. **POST /api/rider/ride/request**
   - Accept full payload with all special requirements
   - Trigger auto-dispatch on success
   - Return fare estimate in response

---

## Configuration & Environment Variables

### Frontend (.env)

```bash
VITE_API_BASE_URL=http://localhost:3000
VITE_SOCKET_URL=http://localhost:3000
VITE_GOOGLE_MAPS_API_KEY=your_google_maps_key
VITE_STRIPE_PUBLIC_KEY=pk_test_...
VITE_MAP_TILE_URL=https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png
```

### Backend (.env)

```bash
AUTO_DISPATCH_ENABLED=true
DEFAULT_DISPATCH_STRATEGY=ZONE_QUEUE
MAX_DISPATCH_RADIUS_KM=5.0
GOOGLE_MAPS_API_KEY=your_google_maps_key
STRIPE_SECRET_KEY=sk_test_...
```

---

## Testing Checklist

### Manual Testing Scenarios:

- [ ] Login as dispatcher, verify access
- [ ] Login as non-dispatcher, verify restriction
- [ ] Create job with all fields populated
- [ ] Create job with minimal fields (pickup, dropoff only)
- [ ] Create job "Now" and verify auto-dispatch triggers
- [ ] Create job "Later" and verify scheduled correctly
- [ ] Manual assignment via dropdown works
- [ ] Job appears in correct status tab in real-time
- [ ] Driver accepts job → moves to ASSIGNED tab
- [ ] Driver starts meter → moves to ACTIVE tab
- [ ] Driver completes job → moves to FINISHED tab
- [ ] Cancel job → moves to CANCELLED tab
- [ ] Driver rejects job → auto-dispatch tries next driver
- [ ] No drivers available → stays in UNASSIGNED
- [ ] Driver goes offline → removed from map and list
- [ ] Driver goes online → appears on map and list
- [ ] Driver location updates in real-time on map
- [ ] Driver enters zone → appears in zone queue
- [ ] Driver leaves zone → removed from zone queue
- [ ] Zone queue maintains FIFO order
- [ ] Search zones by name works
- [ ] Filter drivers by status works
- [ ] Map markers colored by driver status
- [ ] Selected job shows pickup/dropoff polyline
- [ ] Socket disconnect/reconnect handled gracefully
- [ ] Logout clears all data and returns to login

### Unit Tests to Write:

```javascript
// useDispatchController.test.ts
describe("mapDriver", () => {
  it("correctly maps driver status", () => {});
  it("extracts position from coordinates", () => {});
  it("identifies active ride", () => {});
});

// autoDispatchService.test.js
describe("Auto-dispatch", () => {
  it("finds zone containing pickup point", () => {});
  it("selects first available driver from queue", () => {});
  it("falls back to radius search if queue empty", () => {});
  it("selects closest driver within radius", () => {});
  it("returns unassigned if no drivers within 5km", () => {});
  it("handles driver rejection and retries", () => {});
});

// queueManagement.test.js
describe("Queue Management", () => {
  it("adds driver to back of queue", () => {});
  it("removes driver from all queues on zone change", () => {});
  it("maintains FIFO order", () => {});
  it("prevents duplicate entries", () => {});
});
```

---

## Implementation Timeline

### Phase 1: Core Functionality (Week 1-2)

- [ ] Complete JobComposer form with all fields
- [ ] Implement auto-dispatch service
- [ ] Add all socket event handlers
- [ ] Implement queue management logic
- [ ] Database migrations for auto-dispatch

### Phase 2: Integrations (Week 3)

- [ ] Google Maps geocoding integration
- [ ] Customer search functionality
- [ ] Fare estimation API
- [ ] Stripe payment intents

### Phase 3: Polish (Week 4)

- [ ] Toast notifications
- [ ] Loading states and skeletons
- [ ] Empty states
- [ ] Connection status indicator
- [ ] Error boundaries

### Phase 4: Testing & Deployment (Week 5)

- [ ] Write unit tests
- [ ] Manual testing all scenarios
- [ ] Performance optimization
- [ ] Documentation
- [ ] Deploy to staging
- [ ] User acceptance testing

---

## Known Issues & Decisions Needed

1. **Geocoding Provider**: Need to decide between Google Maps (paid), Mapbox (paid), or Nominatim (free but rate-limited)

   - **Recommendation**: Google Maps for accuracy in Qatar

2. **Queue vs Closest Logic**: Company setting or per-job override?

   - **Recommendation**: Company-level default with manual override per job

3. **Driver Rejection Limit**: How many rejections before giving up?

   - **Recommendation**: Try all available drivers, then leave unassigned

4. **Zone Overlap**: What happens if zones overlap?

   - **Recommendation**: Use zone priority field, or smallest zone wins

5. **Scheduled Rides**: When to trigger auto-dispatch for "later" rides?
   - **Recommendation**: X minutes before scheduled time (configurable, default 5 min)

---

## Success Metrics

- **Dispatch Time**: Average time from job creation to driver assignment < 30 seconds
- **Auto-Dispatch Success Rate**: > 85% of jobs automatically assigned
- **Driver Utilization**: Queue system ensures fair distribution
- **Real-Time Accuracy**: Position updates < 3 seconds lag
- **System Uptime**: > 99.5% availability during operating hours

---

## Appendix: File Structure

```
frontend/dispatch/
├── src/
│   ├── components/
│   │   ├── auth/
│   │   │   └── LoginForm.tsx ✅
│   │   ├── jobs/
│   │   │   ├── JobBoard.tsx ✅
│   │   │   ├── JobComposer.tsx ⚠️ (needs completion)
│   │   │   ├── JobCard.tsx (new)
│   │   │   └── AddressAutocomplete.tsx (new)
│   │   ├── drivers/
│   │   │   ├── DriverStatusPanel.tsx ✅
│   │   │   └── DriverCard.tsx (new)
│   │   ├── zones/
│   │   │   ├── ZoneQueuePanel.tsx ✅
│   │   │   └── ZoneCard.tsx (new)
│   │   ├── map/
│   │   │   ├── DispatchMap.tsx ✅
│   │   │   ├── DriverMarker.tsx (new)
│   │   │   └── RoutePolyline.tsx (new)
│   │   └── layout/
│   │       └── DispatchLayout.tsx ✅
│   ├── hooks/
│   │   ├── useDispatchController.ts ⚠️ (needs event handlers)
│   │   ├── useGeocoding.ts (new)
│   │   └── useAutoDispatch.ts (new)
│   ├── services/
│   │   ├── api.ts ✅
│   │   ├── socket.ts ✅
│   │   ├── authService.ts ✅
│   │   ├── geocodingService.ts (new)
│   │   ├── fareEstimationService.ts (new)
│   │   └── paymentService.ts (new)
│   ├── store/
│   │   ├── useDispatchStore.ts ✅
│   │   └── useAuthStore.ts ✅
│   └── config/
│       ├── endpoints.ts ✅
│       └── environment.ts ✅

backend/
├── services/
│   ├── autoDispatchService.js ❌ (new)
│   ├── queueManagementService.js ❌ (new)
│   ├── fareCalculationService.js ❌ (new)
│   └── notificationService.js ⚠️ (enhance)
├── controllers/
│   ├── dispatchController.js ❌ (new)
│   └── fareController.js ❌ (new)
└── routes/
    ├── dispatch.js ❌ (new)
    └── fare.js ❌ (new)
```

**Legend**:

- ✅ Complete
- ⚠️ Needs Enhancement
- ❌ Not Yet Implemented

---

## Next Steps

1. Review this document with the team
2. Prioritize features based on business needs
3. Set up development environment
4. Begin Phase 1 implementation
5. Schedule daily standups to track progress

---

**Document Prepared By**: GitHub Copilot  
**Date**: October 14, 2025  
**Version**: 1.0
