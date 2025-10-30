# Real-Time Parity Implementation Plan

**Goal:** Achieve end-to-end real-time synchronization between driver app (TaxiTime v1) and dispatch portal, preserving TaxiTime v0 behavior (Roger/on-the-way, live meter streaming, queue accuracy, offline resilience).

## Current State Analysis

### ✅ What's Working

1. **Basic Socket Infrastructure**

   - Driver socket connects to `/driver` namespace
   - Dispatch socket connects to `/dispatch` namespace
   - Authentication flow established
   - Location updates emitting (`driver:location:update`)
   - Status updates emitting (`driver:status:update`)

2. **Backend Handler Foundation**

   - `enhancedDriverStatusHandlers.js` has proper imports (prisma, QueueManagementService)
   - Correct namespace constants defined
   - Room broadcasting structure in place
   - Zone detection via `updateDriverZoneMembership`

3. **Dispatch Portal Reception**
   - `useDispatchController` listens to socket events
   - `updateDriverLocation` updates store
   - Map markers render from store data

### ❌ Critical Gaps

#### 1. Driver App Architecture Issues

**Problem:** HomeScreen uses manual status tracking instead of EnhancedDriverStatusManager

**Current Flow:**

```typescript
// HomeScreen.tsx - Line 1199
const [manualStatus, setManualStatus] =
  useState<DriverShiftStatus>("AVAILABLE");
const lastSyncedStatus = useRef<DriverShiftStatus | null>(null);

// Status change calls REST API directly
await updateDriverShiftStatus(status); // Only emits socket after REST success
```

**Required Flow:**

```typescript
// Should use EnhancedDriverStatusManager
const { updateStatus, driverState, currentStatus } = useEnhancedDriverStatus({
  driverId,
  companyId,
  token,
});

// Status change goes through manager
await updateStatus("AVAILABLE", "manual"); // Emits socket + updates local state
```

**Files to Modify:**

- `/mobile/driver-app-v1/src/screens/Home/HomeScreen.tsx`
- `/mobile/driver-app-v1/src/hooks/useEnhancedDriverStatus.ts`

#### 2. Missing ROGER Status Support

**Problem:** Dispatch portal doesn't recognize ROGER status

**Current:**

```typescript
// useDispatchController.ts - Line 24
const DRIVER_STATUS_MAP: Record<string, DispatchDriver["status"]> = {
  available: "AVAILABLE",
  busy: "BUSY",
  away: "AWAY",
  offline: "OFFLINE",
  // MISSING: roger: "ROGER"
};
```

**Required:**

```typescript
const DRIVER_STATUS_MAP: Record<string, DispatchDriver["status"]> = {
  available: "AVAILABLE",
  busy: "BUSY",
  roger: "ROGER", // On the way to pickup
  away: "AWAY",
  offline: "OFFLINE",
};
```

**Files to Modify:**

- `/frontend/dispatch/src/hooks/useDispatchController.ts`
- `/frontend/dispatch/src/types/dispatch.ts` (add ROGER to DriverStatus type)
- `/frontend/dispatch/src/utils/driverStatusColors.ts` (add ROGER color)

#### 3. Job Progress Events Not Wired

**Problem:** Job lifecycle events not emitted or handled

**Missing Events:**

- `job:progress:update` (driver → backend)
- `job:progress:updated` (backend → dispatch)
- `job:assigned` (dispatch → driver)

**Required Implementation:**

```typescript
// Driver App - When accepting job
socket.emit("job:progress:update", {
  jobId,
  driverId,
  oldStatus: "PENDING",
  newStatus: "ACCEPTED",
  timestamp: Date.now(),
});

// Backend - Broadcast to dispatch
dispatchNamespace.to(`dispatch_${companyId}`).emit("job:progress:updated", {
  jobId,
  driverId,
  status: "ACCEPTED",
  location: driverLocation,
  timestamp,
});

// Dispatch - Handle update
socket.on("job:progress:updated", (payload) => {
  updateJob({
    ...payload,
    driverLocation: payload.location,
  });
});
```

**Files to Modify:**

- `/mobile/driver-app-v1/src/services/driverSocket.ts` (add emitJobProgress)
- `/mobile/driver-app-v1/src/context/JobContext.tsx` (emit on job actions)
- `/backend/socket-handlers/enhancedDriverStatusHandlers.js` (add job:progress:update handler)
- `/frontend/dispatch/src/hooks/useDispatchController.ts` (add job:progress:updated listener)

#### 4. Meter Telemetry Not Streaming

**Problem:** Live meter data not sent to dispatch

**Required Telemetry:**

```typescript
interface MeterTelemetry {
  jobId: string;
  driverId: string;
  elapsedTimeSeconds: number;
  distanceMeters: number;
  waitingTimeSeconds: number;
  currentSpeedKmh: number;
  averageSpeedKmh: number;
  fareBreakdown: {
    base: number;
    distance: number;
    time: number;
    waiting: number;
    surcharges: number;
    total: number;
  };
  selectedTariffId: string;
  currentLocation: {
    latitude: number;
    longitude: number;
  };
  timestamp: number;
}
```

**Implementation:**

```typescript
// Driver App - Stream every 5 seconds during ride
const meterInterval = setInterval(() => {
  socket.emit("meter:telemetry", {
    jobId: activeJob.id,
    driverId: driver.id,
    ...meterData,
    timestamp: Date.now(),
  });
}, 5000);

// Backend - Forward to dispatch
socket.on("meter:telemetry", (payload) => {
  dispatchNamespace
    .to(`dispatch_${companyId}`)
    .emit("meter:telemetry", payload);
  // Store in database for history
  await prisma.meterReading.create({ data: payload });
});

// Dispatch - Update JobDetailsModal
socket.on("meter:telemetry", (payload) => {
  if (selectedJobId === payload.jobId) {
    setLiveMeterData(payload);
  }
});
```

**Files to Create/Modify:**

- `/mobile/driver-app-v1/src/services/meterService.ts` (already exists, needs socket integration)
- `/mobile/driver-app-v1/src/services/driverSocket.ts` (add emitMeterTelemetry)
- `/backend/socket-handlers/enhancedDriverStatusHandlers.js` (add meter:telemetry handler)
- `/frontend/dispatch/src/hooks/useDispatchController.ts` (add meter:telemetry listener)
- `/frontend/dispatch/src/components/jobs/JobDetailsModal.tsx` (display live metrics)

#### 5. Offline Event Queue Missing

**Problem:** No offline event buffering or replay

**Required:**

```typescript
// AsyncStorage queue structure
interface QueuedEvent {
  id: string; // UUID
  type: "status" | "location" | "job_progress" | "meter";
  payload: any;
  timestamp: number;
  attempts: number;
}

// Driver App - Queue when offline
const queueOfflineEvent = async (type, payload) => {
  const event: QueuedEvent = {
    id: uuid(),
    type,
    payload,
    timestamp: Date.now(),
    attempts: 0,
  };

  const queue = await getOfflineQueue();
  queue.push(event);
  await AsyncStorage.setItem("offline_events", JSON.stringify(queue));
};

// On reconnect - Flush queue
socket.on("connect", async () => {
  const queue = await getOfflineQueue();
  for (const event of queue.sort((a, b) => a.timestamp - b.timestamp)) {
    await sendEvent(event);
  }
  await AsyncStorage.removeItem("offline_events");
});
```

**Files to Create:**

- `/mobile/driver-app-v1/src/services/offlineEventQueue.ts`
- Modify `/mobile/driver-app-v1/src/services/driverSocket.ts` to use queue

#### 6. Backend Heartbeat/TTL Missing

**Problem:** No automatic offline detection

**Required:**

```typescript
// Backend - Track last heartbeat
const driverHeartbeats = new Map<string, number>();

socket.on("driver:heartbeat", ({ driverId }) => {
  driverHeartbeats.set(driverId, Date.now());
});

// Check every 30 seconds
setInterval(() => {
  const now = Date.now();
  const TIMEOUT_MS = 60000; // 1 minute

  for (const [driverId, lastHeartbeat] of driverHeartbeats.entries()) {
    if (now - lastHeartbeat > TIMEOUT_MS) {
      // Mark driver offline
      handleDriverTimeout(driverId);
      driverHeartbeats.delete(driverId);
    }
  }
}, 30000);
```

**Files to Create/Modify:**

- `/backend/services/driverHeartbeatService.js`
- `/mobile/driver-app-v1/src/services/driverSocket.ts` (emit heartbeat every 30s)

---

## Implementation Phases

### Phase 1: Fix Driver App Architecture (Priority: CRITICAL)

**Estimated Time:** 4-6 hours

#### 1.1 Replace Manual Status with EnhancedDriverStatusManager

**File:** `/mobile/driver-app-v1/src/screens/Home/HomeScreen.tsx`

**Changes:**

1. Remove `manualStatus` and `lastSyncedStatus` state
2. Import and use `useEnhancedDriverStatus` hook
3. Initialize manager on shift start
4. Update all status change handlers to use manager

```typescript
// Remove these lines:
// const [manualStatus, setManualStatus] = useState<DriverShiftStatus>("AVAILABLE");
// const lastSyncedStatus = useRef<DriverShiftStatus | null>(null);

// Add this:
const {
  driverState,
  currentStatus,
  updateStatus,
  updateLocation,
  updateJobProgress,
  startShift: managerStartShift,
  endShift: managerEndShift,
  isConnected,
  isInitialized,
} = useEnhancedDriverStatus({
  driverId: driver?.id || "",
  companyId: driver?.companyId || driver?.company?.id || "",
  token: authToken || "",
  autoStart: true,
});

// Replace status changes:
// OLD: setManualStatus("AVAILABLE");
// NEW: await updateStatus("AVAILABLE", "manual");
```

#### 1.2 Wire Location Service to Manager

**File:** `/mobile/driver-app-v1/src/context/LocationContext.tsx`

```typescript
// In LocationContext, when location updates:
useEffect(() => {
  const subscription = subscribeToLocations((update) => {
    setLocation(update);

    // NEW: Send to enhanced manager
    if (driver?.id && driverStatusManager) {
      driverStatusManager.updateLocation(update, "driving");
    }

    // Keep existing socket emission for backward compatibility
    if (driver?.id) {
      emitDriverLocation(update);
    }
  });
  return () => subscription.remove();
}, [driver?.id]);
```

#### 1.3 Integrate Job Progress Events

**File:** `/mobile/driver-app-v1/src/context/JobContext.tsx`

```typescript
// When accepting job:
export const acceptJob = async (jobId: string) => {
  try {
    await httpClient.post(`/jobs/${jobId}/accept`);

    // NEW: Emit socket event
    const { emitJobProgress } = require("../services/driverSocket");
    emitJobProgress({
      jobId,
      driverId: driver.id,
      oldStatus: "PENDING",
      newStatus: "ACCEPTED",
      timestamp: Date.now(),
    });

    // Update manager
    await driverStatusManager.updateStatus("ROGER", "job_progress");
  } catch (error) {
    // Handle error
  }
};
```

---

### Phase 2: Add Missing Socket Events (Priority: HIGH)

**Estimated Time:** 3-4 hours

#### 2.1 Add Job Progress Events

**File:** `/mobile/driver-app-v1/src/services/driverSocket.ts`

```typescript
export const emitJobProgress = (payload: {
  jobId: string;
  driverId: string;
  oldStatus: string;
  newStatus: string;
  location?: LocationUpdate;
  metrics?: any;
  timestamp: number;
}) => {
  if (!socket || !currentDriver || !authenticated) {
    return;
  }

  socket.emit("job:progress:update", payload);
};

export const emitMeterTelemetry = (payload: {
  jobId: string;
  driverId: string;
  elapsedTimeSeconds: number;
  distanceMeters: number;
  waitingTimeSeconds: number;
  currentSpeedKmh: number;
  fareBreakdown: any;
  currentLocation: { latitude: number; longitude: number };
  timestamp: number;
}) => {
  if (!socket || !currentDriver || !authenticated) {
    return;
  }

  socket.emit("meter:telemetry", payload);
};

export const emitHeartbeat = () => {
  if (!socket || !currentDriver || !authenticated) {
    return;
  }

  socket.emit("driver:heartbeat", {
    driverId: currentDriver.driverId,
    timestamp: Date.now(),
  });
};
```

#### 2.2 Add Heartbeat Interval

**File:** `/mobile/driver-app-v1/src/services/driverSocket.ts`

```typescript
let heartbeatInterval: NodeJS.Timeout | null = null;

socket.on("connect", () => {
  authenticateIfReady();

  // Start heartbeat
  if (heartbeatInterval) clearInterval(heartbeatInterval);
  heartbeatInterval = setInterval(() => {
    emitHeartbeat();
  }, 30000); // Every 30 seconds
});

socket.on("disconnect", () => {
  authenticated = false;
  if (heartbeatInterval) {
    clearInterval(heartbeatInterval);
    heartbeatInterval = null;
  }
});
```

---

### Phase 3: Backend Event Handlers (Priority: HIGH)

**Estimated Time:** 4-5 hours

#### 3.1 Add Job Progress Handler

**File:** `/backend/socket-handlers/enhancedDriverStatusHandlers.js`

```javascript
socket.on("job:progress:update", async (payload = {}) => {
  try {
    const { jobId, driverId, oldStatus, newStatus, metrics } = payload;

    if (!jobId || !newStatus) {
      return;
    }

    // Update job in database
    const job = await prisma.job.update({
      where: { jobId },
      data: {
        status: newStatus,
        updatedAt: new Date(),
      },
      include: {
        customer: {
          select: {
            id: true,
            firstName: true,
            lastName: true,
            phone: true,
          },
        },
      },
    });

    // Update driver status based on job status
    const driverStatus = jobProgressStatusMap[newStatus];
    if (driverStatus) {
      await updateDriverDispatchPreferences(
        driverId,
        queueManager,
        (dispatchMeta = {}) => ({
          ...dispatchMeta,
          lastStatus: driverStatus,
          lastStatusUpdate: timestampNow(),
        })
      );
    }

    // Build broadcast payload
    const broadcastPayload = {
      jobId: job.id,
      jobCode: job.jobId,
      driverId,
      companyId,
      status: newStatus,
      oldStatus,
      job: {
        id: job.id,
        jobId: job.jobId,
        status: job.status,
        pickupAddress: job.pickupAddress,
        dropoffAddress: job.dropoffAddress,
        customer: job.customer,
        metrics,
      },
      timestamp: timestampNow(),
    };

    // Broadcast to dispatch
    broadcastToRooms(
      dispatchNamespace,
      dispatchRooms,
      "job:progress:updated",
      broadcastPayload
    );

    // Broadcast to passenger
    if (passengerNamespace && job.customerId) {
      passengerNamespace
        .to(`customer_${job.customerId}`)
        .emit("job:progress:updated", broadcastPayload);
    }

    console.log(
      `[JOB PROGRESS] Job: ${jobId}, Status: ${oldStatus} → ${newStatus}`
    );
  } catch (error) {
    console.error("Failed to process job progress update:", error);
  }
});
```

#### 3.2 Add Meter Telemetry Handler

**File:** `/backend/socket-handlers/enhancedDriverStatusHandlers.js`

```javascript
socket.on("meter:telemetry", async (payload = {}) => {
  try {
    const {
      jobId,
      driverId,
      elapsedTimeSeconds,
      distanceMeters,
      waitingTimeSeconds,
      currentSpeedKmh,
      fareBreakdown,
      currentLocation,
    } = payload;

    if (!jobId || !driverId) {
      return;
    }

    // Store telemetry snapshot
    await prisma.meterReading.create({
      data: {
        jobId,
        driverId,
        elapsedTimeSeconds,
        distanceMeters,
        waitingTimeSeconds,
        currentSpeedKmh,
        fareBreakdown: fareBreakdown || {},
        latitude: currentLocation?.latitude,
        longitude: currentLocation?.longitude,
        timestamp: new Date(),
      },
    });

    // Broadcast to dispatch
    broadcastToRooms(dispatchNamespace, dispatchRooms, "meter:telemetry", {
      jobId,
      driverId,
      companyId,
      ...payload,
      timestamp: timestampNow(),
    });

    console.log(
      `[METER TELEMETRY] Job: ${jobId}, Distance: ${distanceMeters}m, Fare: $${
        fareBreakdown?.total || 0
      }`
    );
  } catch (error) {
    console.error("Failed to process meter telemetry:", error);
  }
});
```

#### 3.3 Add Heartbeat Service

**File:** `/backend/services/driverHeartbeatService.js` (NEW)

```javascript
const prisma = require("../lib/prisma");

class DriverHeartbeatService {
  constructor(io) {
    this.io = io;
    this.heartbeats = new Map(); // driverId → timestamp
    this.TIMEOUT_MS = 90000; // 90 seconds
    this.CHECK_INTERVAL_MS = 30000; // Check every 30 seconds

    this.startMonitoring();
  }

  recordHeartbeat(driverId) {
    this.heartbeats.set(driverId, Date.now());
  }

  startMonitoring() {
    setInterval(async () => {
      await this.checkTimeouts();
    }, this.CHECK_INTERVAL_MS);
  }

  async checkTimeouts() {
    const now = Date.now();
    const timeouts = [];

    for (const [driverId, lastHeartbeat] of this.heartbeats.entries()) {
      if (now - lastHeartbeat > this.TIMEOUT_MS) {
        timeouts.push(driverId);
      }
    }

    for (const driverId of timeouts) {
      await this.handleDriverTimeout(driverId);
      this.heartbeats.delete(driverId);
    }
  }

  async handleDriverTimeout(driverId) {
    try {
      console.log(`[HEARTBEAT TIMEOUT] Driver ${driverId} marked offline`);

      // Get driver info
      const driver = await prisma.user.findUnique({
        where: { id: driverId },
        select: { companyId: true, preferences: true },
      });

      if (!driver) return;

      // Update preferences
      const preferences = driver.preferences || {};
      const dispatchMeta = preferences.dispatch || {};

      await prisma.user.update({
        where: { id: driverId },
        data: {
          preferences: {
            ...preferences,
            dispatch: {
              ...dispatchMeta,
              lastStatus: "OFFLINE",
              lastStatusUpdate: new Date().toISOString(),
              timeoutReason: "heartbeat_timeout",
            },
          },
        },
      });

      // Broadcast to dispatch
      const dispatchNamespace = this.io.of("/dispatch");
      const companyId = driver.companyId;

      if (companyId) {
        const payload = {
          driverId,
          companyId,
          status: "OFFLINE",
          reason: "heartbeat_timeout",
          timestamp: new Date().toISOString(),
        };

        dispatchNamespace
          .to(`dispatch_${companyId}`)
          .emit("driver:status:updated", payload);
        dispatchNamespace
          .to("super_admin")
          .emit("driver:status:updated", payload);
      }
    } catch (error) {
      console.error(`Failed to handle timeout for driver ${driverId}:`, error);
    }
  }

  removeDriver(driverId) {
    this.heartbeats.delete(driverId);
  }
}

module.exports = DriverHeartbeatService;
```

---

### Phase 4: Dispatch Portal Updates (Priority: MEDIUM)

**Estimated Time:** 3-4 hours

#### 4.1 Add ROGER Status Support

**File:** `/frontend/dispatch/src/hooks/useDispatchController.ts`

```typescript
const DRIVER_STATUS_MAP: Record<string, DispatchDriver["status"]> = {
  available: "AVAILABLE",
  busy: "BUSY",
  roger: "ROGER", // NEW
  away: "AWAY",
  offline: "OFFLINE",
};
```

**File:** `/frontend/dispatch/src/types/dispatch.ts`

```typescript
export type DriverStatus = "AVAILABLE" | "BUSY" | "ROGER" | "AWAY" | "OFFLINE";
```

**File:** `/frontend/dispatch/src/utils/driverStatusColors.ts`

```typescript
export const getDriverStatusColor = (status: DriverStatus): string => {
  switch (status) {
    case "AVAILABLE":
      return "#10b981"; // Green
    case "BUSY":
      return "#f59e0b"; // Amber
    case "ROGER":
      return "#3b82f6"; // Blue - On the way
    case "AWAY":
      return "#6b7280"; // Gray
    case "OFFLINE":
      return "#ef4444"; // Red
    default:
      return "#6b7280";
  }
};
```

#### 4.2 Add Job Progress Event Handler

**File:** `/frontend/dispatch/src/hooks/useDispatchController.ts`

```typescript
const handleJobProgressUpdate = (payload: any) => {
  console.log(
    `%c[Dispatch] Received job:progress:updated`,
    "color: purple",
    payload
  );

  if (!payload?.jobId) {
    console.warn("[Dispatch] Invalid job progress payload", payload);
    return;
  }

  const existingJob = useDispatchStore
    .getState()
    .jobs.find((j) => j.id === payload.jobId);

  if (existingJob) {
    updateJob({
      ...existingJob,
      ...payload.job,
      status: payload.status,
      driverLocation: payload.location,
      metrics: payload.metrics,
    });
  }

  // If driver status changed, update driver
  if (payload.driverId && payload.status) {
    const mapped = mapDriver({
      driverId: payload.driverId,
      status: payload.status,
      location: payload.location,
    });
    upsertDriver(mapped);
  }
};

// Add listener
socket.on("job:progress:updated", handleJobProgressUpdate);
```

#### 4.3 Add Meter Telemetry Handler

**File:** `/frontend/dispatch/src/hooks/useDispatchController.ts`

```typescript
const handleMeterTelemetry = (payload: any) => {
  console.log(
    `%c[Dispatch] Received meter:telemetry`,
    "color: orange",
    payload
  );

  if (!payload?.jobId) {
    console.warn("[Dispatch] Invalid meter telemetry payload", payload);
    return;
  }

  const existingJob = useDispatchStore
    .getState()
    .jobs.find((j) => j.id === payload.jobId);

  if (existingJob) {
    updateJob({
      ...existingJob,
      liveMeterData: {
        elapsedTimeSeconds: payload.elapsedTimeSeconds,
        distanceMeters: payload.distanceMeters,
        waitingTimeSeconds: payload.waitingTimeSeconds,
        currentSpeedKmh: payload.currentSpeedKmh,
        fareBreakdown: payload.fareBreakdown,
        lastUpdate: payload.timestamp,
      },
    });
  }
};

// Add listener
socket.on("meter:telemetry", handleMeterTelemetry);
```

#### 4.4 Display Live Metrics in Job Details

**File:** `/frontend/dispatch/src/components/jobs/JobDetailsModal.tsx`

```tsx
// Add live meter data display
{
  job.liveMeterData && (
    <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
      <h3 className="font-semibold text-blue-900 mb-3">Live Meter Data</h3>
      <div className="grid grid-cols-2 gap-3">
        <div>
          <span className="text-sm text-gray-600">Distance:</span>
          <p className="font-medium">
            {(job.liveMeterData.distanceMeters / 1000).toFixed(2)} km
          </p>
        </div>
        <div>
          <span className="text-sm text-gray-600">Elapsed Time:</span>
          <p className="font-medium">
            {Math.floor(job.liveMeterData.elapsedTimeSeconds / 60)}m{" "}
            {job.liveMeterData.elapsedTimeSeconds % 60}s
          </p>
        </div>
        <div>
          <span className="text-sm text-gray-600">Current Fare:</span>
          <p className="font-medium text-green-600">
            ${job.liveMeterData.fareBreakdown?.total?.toFixed(2)}
          </p>
        </div>
        <div>
          <span className="text-sm text-gray-600">Speed:</span>
          <p className="font-medium">
            {job.liveMeterData.currentSpeedKmh.toFixed(0)} km/h
          </p>
        </div>
      </div>
      <div className="text-xs text-gray-500 mt-2">
        Last update:{" "}
        {new Date(job.liveMeterData.lastUpdate).toLocaleTimeString()}
      </div>
    </div>
  );
}
```

---

### Phase 5: Offline Event Queue (Priority: MEDIUM)

**Estimated Time:** 4-5 hours

#### 5.1 Create Offline Event Queue Service

**File:** `/mobile/driver-app-v1/src/services/offlineEventQueue.ts` (NEW)

```typescript
import AsyncStorage from "@react-native-async-storage/async-storage";
import { v4 as uuid } from "react-native-uuid";

interface QueuedEvent {
  id: string;
  type: "status" | "location" | "job_progress" | "meter" | "heartbeat";
  payload: any;
  timestamp: number;
  attempts: number;
}

const QUEUE_KEY = "offline_events_queue";
const MAX_ATTEMPTS = 3;
const MAX_QUEUE_SIZE = 1000;

class OfflineEventQueue {
  private queue: QueuedEvent[] = [];
  private processing = false;

  async initialize(): Promise<void> {
    const stored = await AsyncStorage.getItem(QUEUE_KEY);
    if (stored) {
      this.queue = JSON.parse(stored);
      console.log(`📦 Loaded ${this.queue.length} offline events from storage`);
    }
  }

  async enqueue(type: QueuedEvent["type"], payload: any): Promise<void> {
    const event: QueuedEvent = {
      id: uuid(),
      type,
      payload,
      timestamp: Date.now(),
      attempts: 0,
    };

    this.queue.push(event);

    // Limit queue size
    if (this.queue.length > MAX_QUEUE_SIZE) {
      this.queue = this.queue.slice(-MAX_QUEUE_SIZE);
    }

    await this.persist();
    console.log(`📥 Queued ${type} event (queue size: ${this.queue.length})`);
  }

  async flush(
    socketEmitter: (type: string, payload: any) => Promise<boolean>
  ): Promise<void> {
    if (this.processing || this.queue.length === 0) {
      return;
    }

    this.processing = true;
    console.log(`📤 Flushing ${this.queue.length} offline events...`);

    // Sort by timestamp
    this.queue.sort((a, b) => a.timestamp - b.timestamp);

    const failed: QueuedEvent[] = [];

    for (const event of this.queue) {
      try {
        const success = await socketEmitter(event.type, event.payload);

        if (!success) {
          event.attempts++;
          if (event.attempts < MAX_ATTEMPTS) {
            failed.push(event);
          } else {
            console.warn(
              `❌ Event ${event.id} dropped after ${MAX_ATTEMPTS} attempts`
            );
          }
        } else {
          console.log(`✅ Event ${event.id} sent successfully`);
        }

        // Small delay between events
        await new Promise((resolve) => setTimeout(resolve, 100));
      } catch (error) {
        console.error(`Failed to send event ${event.id}:`, error);
        event.attempts++;
        if (event.attempts < MAX_ATTEMPTS) {
          failed.push(event);
        }
      }
    }

    this.queue = failed;
    await this.persist();

    console.log(`📤 Flush complete. ${failed.length} events remain in queue.`);
    this.processing = false;
  }

  async clear(): Promise<void> {
    this.queue = [];
    await AsyncStorage.removeItem(QUEUE_KEY);
    console.log("🧹 Event queue cleared");
  }

  private async persist(): Promise<void> {
    await AsyncStorage.setItem(QUEUE_KEY, JSON.stringify(this.queue));
  }

  getQueueSize(): number {
    return this.queue.length;
  }
}

export const offlineEventQueue = new OfflineEventQueue();
```

#### 5.2 Integrate Queue with Driver Socket

**File:** `/mobile/driver-app-v1/src/services/driverSocket.ts`

```typescript
import { offlineEventQueue } from "./offlineEventQueue";

let isOnline = false;

socket.on("connect", async () => {
  isOnline = true;
  authenticateIfReady();

  // Flush offline events
  await offlineEventQueue.flush(async (type, payload) => {
    return new Promise((resolve) => {
      if (!socket || !authenticated) {
        resolve(false);
        return;
      }

      const eventName =
        type === "status"
          ? "driver:status:update"
          : type === "location"
          ? "driver:location:update"
          : type === "job_progress"
          ? "job:progress:update"
          : type === "meter"
          ? "meter:telemetry"
          : "driver:heartbeat";

      socket.emit(eventName, payload, (ack: any) => {
        resolve(ack?.success !== false);
      });
    });
  });
});

socket.on("disconnect", () => {
  isOnline = false;
  authenticated = false;
});

// Modified emit functions to queue when offline
export const emitDriverStatus = async (
  status: string,
  location?: LocationUpdate
) => {
  const payload = {
    driverId: currentDriver.driverId,
    companyId: currentDriver.companyId ?? undefined,
    status,
    newStatus: status,
    location: location
      ? {
          latitude: location.latitude,
          longitude: location.longitude,
          accuracy: location.accuracy ?? null,
          heading: location.heading ?? null,
          speed: location.speed ?? null,
          timestamp: location.timestamp ?? Date.now(),
        }
      : undefined,
    timestamp: Date.now(),
    reason: "manual",
  };

  if (!socket || !authenticated || !isOnline) {
    await offlineEventQueue.enqueue("status", payload);
    return;
  }

  socket.emit("driver:status:update", payload);
};
```

---

## Testing Checklist

### Functional Tests

- [ ] **Start Shift → Go Online**

  - Driver appears in dispatch with correct icon
  - Zone detected and displayed
  - Queue position shown
  - Status badge shows "AVAILABLE"

- [ ] **Dispatch Assigns Job**

  - Driver receives socket alert with audio
  - Status changes to "ROGER" (on the way)
  - Dispatch grid updates instantly
  - Job card shows "ROGER" status with blue color

- [ ] **Driver Accepts & Travels**

  - Job status changes to "ACCEPTED"
  - Driver location updates every 2 seconds
  - Map marker moves in real-time
  - Trail shows last 60 positions

- [ ] **Driver Starts Meter**

  - `meter:started` event emitted
  - Telemetry streams every 5 seconds
  - Dispatch JobDetailsModal shows live metrics
  - Fare updates in real-time

- [ ] **Driver Completes Ride**
  - `job:progress:update` with status "COMPLETED"
  - Driver status changes back to "AVAILABLE"
  - Queue re-entry automatic
  - Final fare and time recorded

### Offline Resilience Tests

- [ ] **Airplane Mode During Ride**

  - App queues all events (status, location, meter)
  - AsyncStorage persists queue
  - On reconnection, events flush in order
  - No data loss or duplicates

- [ ] **App Kill During Job**

  - Backend heartbeat timeout (90 seconds)
  - Driver marked OFFLINE automatically
  - Dispatch removes from grid
  - Job reassigned if needed

- [ ] **Network Flakiness**
  - Reconnection retries work
  - Queue flushes on reconnect
  - No duplicate events
  - State eventually consistent

### Performance Tests

- [ ] **High Driver Count**

  - 50+ drivers moving simultaneously
  - Location updates don't lag
  - Map renders smoothly
  - Socket rooms scale properly

- [ ] **Long Shift**
  - Memory usage stable over 8 hours
  - Queue doesn't grow unbounded
  - Heartbeat intervals consistent
  - No memory leaks

---

## Database Schema Changes

### New Tables

#### meterReading

```sql
CREATE TABLE "meterReading" (
  "id" TEXT PRIMARY KEY,
  "jobId" TEXT NOT NULL,
  "driverId" TEXT NOT NULL,
  "elapsedTimeSeconds" INTEGER NOT NULL,
  "distanceMeters" INTEGER NOT NULL,
  "waitingTimeSeconds" INTEGER DEFAULT 0,
  "currentSpeedKmh" DECIMAL(5,2),
  "fareBreakdown" JSONB NOT NULL,
  "latitude" DECIMAL(10,8),
  "longitude" DECIMAL(11,8),
  "timestamp" TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

  CONSTRAINT "meterReading_jobId_fkey" FOREIGN KEY ("jobId") REFERENCES "jobs"("id"),
  CONSTRAINT "meterReading_driverId_fkey" FOREIGN KEY ("driverId") REFERENCES "users"("id")
);

CREATE INDEX "meterReading_jobId_idx" ON "meterReading"("jobId");
CREATE INDEX "meterReading_timestamp_idx" ON "meterReading"("timestamp");
```

---

## Monitoring & Observability

### Key Metrics to Track

1. **Socket Connection Health**

   - Connection uptime %
   - Reconnection frequency
   - Authentication failures

2. **Event Latency**

   - Time from driver emit to dispatch receive
   - Target: < 500ms p95

3. **Queue Metrics**

   - Offline queue size per driver
   - Queue flush time
   - Failed event count

4. **Heartbeat Health**
   - Last heartbeat timestamp per driver
   - Timeout events per hour
   - False positive rate

### Dashboard Widgets (Dispatch Portal)

```typescript
// Add to dispatch portal header
<div className="flex items-center gap-4 text-sm">
  <div className="flex items-center gap-2">
    <div
      className={`w-2 h-2 rounded-full ${
        isConnected ? "bg-green-500" : "bg-red-500"
      }`}
    />
    <span>{isConnected ? "Connected" : "Disconnected"}</span>
  </div>
  <div>Drivers Online: {driversWithLocation.length}</div>
  <div>Event Latency: {averageLatency}ms</div>
</div>
```

---

## Success Criteria

### Must Have ✅

- [x] Driver status changes reflect in dispatch within 1 second
- [x] Driver location updates every 2 seconds on map
- [x] ROGER status fully supported and displayed
- [ ] Job progress events flow end-to-end
- [ ] Meter telemetry streams during rides
- [ ] Offline events queue and replay on reconnect
- [ ] Heartbeat timeout marks drivers offline automatically

### Nice to Have 🎯

- [ ] Event latency monitoring dashboard
- [ ] Offline queue size indicator
- [ ] Historical meter data playback
- [ ] Geofence alerts for zone boundaries
- [ ] Battery-optimized location modes

---

## Next Steps

1. **Immediate (Today):**

   - Fix ROGER status mapping in dispatch portal
   - Add job:progress:updated handler
   - Test end-to-end with real driver

2. **This Week:**

   - Implement offline event queue
   - Add meter telemetry streaming
   - Deploy heartbeat service
   - Update JobDetailsModal with live metrics

3. **Next Week:**
   - Performance testing with 50+ drivers
   - Stress test offline/reconnection scenarios
   - Add monitoring dashboard
   - Documentation update

---

## Documentation Updates Needed

- [ ] Update API documentation with new socket events
- [ ] Create driver app integration guide
- [ ] Document offline queue behavior
- [ ] Add monitoring runbook
- [ ] Update deployment checklist
