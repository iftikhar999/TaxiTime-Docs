# Quick Start: Critical Fixes (1-2 Hours)

This guide covers the **most critical fixes** to get real-time parity working today. Follow in order.

## Fix 1: Add ROGER Status Support (15 minutes)

### Step 1.1: Update Status Map

**File:** `/frontend/dispatch/src/hooks/useDispatchController.ts`

Find line ~24:

```typescript
const DRIVER_STATUS_MAP: Record<string, DispatchDriver["status"]> = {
  available: "AVAILABLE",
  busy: "BUSY",
  away: "AWAY",
  offline: "OFFLINE",
};
```

Replace with:

```typescript
const DRIVER_STATUS_MAP: Record<string, DispatchDriver["status"]> = {
  available: "AVAILABLE",
  busy: "BUSY",
  roger: "ROGER", // NEW: On the way to pickup
  away: "AWAY",
  offline: "OFFLINE",
};
```

### Step 1.2: Update TypeScript Type

**File:** `/frontend/dispatch/src/types/dispatch.ts`

Find:

```typescript
export type DriverStatus = "AVAILABLE" | "BUSY" | "AWAY" | "OFFLINE";
```

Replace with:

```typescript
export type DriverStatus = "AVAILABLE" | "BUSY" | "ROGER" | "AWAY" | "OFFLINE";
```

### Step 1.3: Add ROGER Color

**File:** `/frontend/dispatch/src/utils/driverStatusColors.ts`

Add to the color function:

```typescript
export const getDriverStatusColor = (status: DriverStatus): string => {
  switch (status) {
    case "AVAILABLE":
      return "#10b981"; // Green
    case "BUSY":
      return "#f59e0b"; // Amber
    case "ROGER":
      return "#3b82f6"; // Blue - NEW
    case "AWAY":
      return "#6b7280"; // Gray
    case "OFFLINE":
      return "#ef4444"; // Red
    default:
      return "#6b7280";
  }
};
```

---

## Fix 2: Add Job Progress Event Handler (20 minutes)

### Step 2.1: Add Socket Emit Function

**File:** `/mobile/driver-app-v1/src/services/driverSocket.ts`

Add this function at the bottom:

```typescript
export const emitJobProgress = (payload: {
  jobId: string;
  driverId: string;
  oldStatus: string;
  newStatus: string;
  location?: LocationUpdate;
  timestamp: number;
}) => {
  if (!socket || !currentDriver || !authenticated) {
    return;
  }

  socket.emit("job:progress:update", payload);
  console.log(
    `📤 Emitted job:progress:update: ${payload.oldStatus} → ${payload.newStatus}`
  );
};
```

### Step 2.2: Backend Handler

**File:** `/backend/socket-handlers/enhancedDriverStatusHandlers.js`

Add this handler inside the `module.exports = (io, socket, driverId, companyId) => {` function:

```javascript
socket.on("job:progress:update", async (payload = {}) => {
  try {
    const { jobId, driverId, oldStatus, newStatus, location } = payload;

    if (!jobId || !newStatus) {
      console.warn("[JOB PROGRESS] Missing jobId or newStatus");
      return;
    }

    console.log(
      `[JOB PROGRESS] Job: ${jobId}, Status: ${oldStatus} → ${newStatus}`
    );

    // Update job status in database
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

    // Update driver status based on job progress
    const statusMapping = {
      ACCEPTED: "ROGER",
      ARRIVED: "BUSY",
      STARTED: "BUSY",
      PICKED_UP: "BUSY",
      IN_PROGRESS: "BUSY",
      COMPLETED: "AVAILABLE",
      CANCELLED: "AVAILABLE",
    };

    const driverStatus = statusMapping[newStatus];
    if (driverStatus) {
      await prisma.user.updateMany({
        where: { id: driverId },
        data: {
          preferences: {
            ...(await prisma.user
              .findUnique({
                where: { id: driverId },
                select: { preferences: true },
              })
              .then((u) => u?.preferences || {})),
            dispatch: {
              lastStatus: driverStatus,
              lastStatusUpdate: new Date().toISOString(),
            },
          },
        },
      });
    }

    // Broadcast to dispatch
    const broadcastPayload = {
      jobId: job.id,
      jobCode: job.jobId,
      driverId,
      companyId,
      status: newStatus,
      oldStatus,
      location,
      job: {
        id: job.id,
        jobId: job.jobId,
        status: job.status,
        pickupAddress: job.pickupAddress,
        dropoffAddress: job.dropoffAddress,
        customer: job.customer,
      },
      timestamp: timestampNow(),
    };

    broadcastToRooms(
      dispatchNamespace,
      dispatchRooms,
      "job:progress:updated",
      broadcastPayload
    );

    console.log(
      `[BROADCAST JOB PROGRESS] Job: ${jobId}, Rooms: ${dispatchRooms.join(
        ", "
      )}`
    );
  } catch (error) {
    console.error("[JOB PROGRESS ERROR]", error);
  }
});
```

### Step 2.3: Dispatch Portal Handler

**File:** `/frontend/dispatch/src/hooks/useDispatchController.ts`

Add this handler inside the `useEffect` that sets up socket listeners:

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

  // Update job in store
  const state = useDispatchStore.getState();
  const existingJob = state.jobs.find(
    (j) => j.id === payload.jobId || j.jobCode === payload.jobCode
  );

  if (existingJob) {
    updateJob({
      ...existingJob,
      ...payload.job,
      status: payload.status,
      driverLocation: payload.location,
    });
  }

  // Update driver status
  if (payload.driverId) {
    const driverStatusMap: Record<string, string> = {
      ACCEPTED: "ROGER",
      ARRIVED: "BUSY",
      STARTED: "BUSY",
      PICKED_UP: "BUSY",
      IN_PROGRESS: "BUSY",
      COMPLETED: "AVAILABLE",
      CANCELLED: "AVAILABLE",
    };

    const newDriverStatus = driverStatusMap[payload.status];
    if (newDriverStatus) {
      const mapped = mapDriver({
        driverId: payload.driverId,
        status: newDriverStatus,
        location: payload.location,
      });
      upsertDriver(mapped);
    }
  }
};

// Add listener
socket.on("job:progress:updated", handleJobProgressUpdate);

// Don't forget to clean up
return () => {
  socket.off("job:progress:updated", handleJobProgressUpdate);
  // ... other cleanups
};
```

---

## Fix 3: Integrate Job Context with Socket (15 minutes)

### Step 3.1: Emit on Job Accept

**File:** `/mobile/driver-app-v1/src/context/JobContext.tsx`

Find the `acceptJob` function and add socket emission:

```typescript
export const acceptJob = async (jobId: string) => {
  try {
    // Existing REST call
    await httpClient.post(`/jobs/${jobId}/accept`);

    // NEW: Emit socket event
    const { emitJobProgress } = require("../services/driverSocket");
    const { driver } = useAuth.getState();

    emitJobProgress({
      jobId,
      driverId: driver?.id || "",
      oldStatus: "PENDING",
      newStatus: "ACCEPTED",
      timestamp: Date.now(),
    });

    // Refresh jobs
    await fetchActiveJobs();

    return true;
  } catch (error) {
    console.error("Failed to accept job:", error);
    throw error;
  }
};
```

---

## Fix 4: Add Heartbeat (10 minutes)

### Step 4.1: Add Heartbeat Emit

**File:** `/mobile/driver-app-v1/src/services/driverSocket.ts`

Add heartbeat function:

```typescript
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

Add heartbeat interval:

```typescript
let heartbeatInterval: NodeJS.Timeout | null = null;

// In socket.on('connect')
socket.on("connect", () => {
  authenticateIfReady();

  // NEW: Start heartbeat
  if (heartbeatInterval) clearInterval(heartbeatInterval);
  heartbeatInterval = setInterval(() => {
    emitHeartbeat();
  }, 30000); // Every 30 seconds

  console.log("✅ Driver socket connected with heartbeat");
});

// In socket.on('disconnect')
socket.on("disconnect", () => {
  authenticated = false;

  // NEW: Clear heartbeat
  if (heartbeatInterval) {
    clearInterval(heartbeatInterval);
    heartbeatInterval = null;
  }

  console.log("❌ Driver socket disconnected");
});
```

### Step 4.2: Backend Heartbeat Handler

**File:** `/backend/socket-handlers/enhancedDriverStatusHandlers.js`

Add inside the module.exports function:

```javascript
socket.on("driver:heartbeat", async (payload = {}) => {
  const { driverId, timestamp } = payload;
  console.log(
    `[HEARTBEAT] Driver ${driverId} at ${new Date(timestamp).toISOString()}`
  );

  // Update last heartbeat in database
  try {
    await prisma.user.update({
      where: { id: driverId },
      data: {
        updatedAt: new Date(),
      },
    });
  } catch (error) {
    console.error("[HEARTBEAT ERROR]", error);
  }
});
```

---

## Testing the Fixes

### Test 1: ROGER Status

1. Open dispatch portal
2. In driver app, accept a job
3. **Expected:** Driver status changes to "ROGER" with blue color
4. **Expected:** Driver card shows "ROGER" badge

### Test 2: Job Progress

1. Driver accepts job
2. **Expected:** Dispatch console shows: `[Dispatch] Received job:progress:updated`
3. **Expected:** Job status updates to "ACCEPTED"
4. **Expected:** Driver status changes to "ROGER"

### Test 3: Heartbeat

1. Check backend nodemon console
2. **Expected:** Every 30 seconds: `[HEARTBEAT] Driver cmgt7lmqs000ymxarz2f1edxx`

---

## Verification Commands

### Check Socket Connection

```bash
# Backend terminal
# Should see:
# [HEARTBEAT] Driver cmgt7lmqs000ymxarz2f1edxx at 2025-10-19T00:50:00.000Z
# [JOB PROGRESS] Job: job_123, Status: PENDING → ACCEPTED
# [BROADCAST JOB PROGRESS] Job: job_123, Rooms: dispatch_cmgt7lmip0005mxarxkkjup1p, company_cmgt7lmip0005mxarxkkjup1p, super_admin, all_dispatchers
```

### Check Browser Console

```javascript
// Dispatch portal console
// Should see purple logs:
// [Dispatch] Received job:progress:updated {jobId: "job_123", status: "ACCEPTED", driverId: "cmgt7lmqs000ymxarz2f1edxx"}
```

### Check Driver App Logs

```bash
# React Native logs
# Should see:
# 📤 Emitted job:progress:update: PENDING → ACCEPTED
# ✅ Driver socket connected with heartbeat
```

---

## Common Issues

### Issue: ROGER status shows as OFFLINE

**Fix:** Clear browser cache and refresh dispatch portal

### Issue: Job progress not updating

**Fix:** Check backend console for errors. Ensure `prisma.job.update` is working

### Issue: Heartbeat not emitting

**Fix:** Check driver socket is authenticated. Look for "✅ Driver authenticated with backend" log

---

## Next Steps After These Fixes

Once these 4 critical fixes are working:

1. ✅ ROGER status displaying correctly
2. ✅ Job progress events flowing
3. ✅ Heartbeat keeping connection alive

Then proceed to:

- [ ] Meter telemetry streaming (Phase 2)
- [ ] Offline event queue (Phase 3)
- [ ] Full HomeScreen migration to EnhancedDriverStatusManager (Phase 4)

---

## Need Help?

Check the full implementation plan: `/docs/REALTIME_PARITY_IMPLEMENTATION_PLAN.md`
