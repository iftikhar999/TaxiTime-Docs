# Job Assignment Flow Documentation

## Overview

This document describes the complete job assignment flow from dispatcher to driver, including status transitions, database updates, and Socket.IO events.

## Flow Diagram

```
┌─────────────┐       ┌──────────────┐       ┌─────────────┐
│  Dispatcher │       │    Backend   │       │   Driver    │
│   (Dispatch │──────▶│   (Node.js)  │──────▶│    (App)    │
│    Panel)   │       │              │       │             │
└─────────────┘       └──────────────┘       └─────────────┘
       │                      │                      │
       │  1. Assign Driver    │                      │
       │─────────────────────▶│                      │
       │                      │                      │
       │                      │  2. Create Assignment│
       │                      │     status: OFFERED  │
       │                      │                      │
       │                      │  3. Update Job       │
       │                      │     status: OFFERED  │
       │                      │                      │
       │                      │  4. Emit Socket.IO   │
       │                      │     job_assigned     │
       │                      ├─────────────────────▶│
       │                      │                      │
       │                      │                  5. Show
       │                      │                  JobOfferScreen
       │                      │                      │
       │                      │  6. Driver Accepts   │
       │                      │◀─────────────────────│
       │                      │  (emitJobProgress)   │
       │                      │                      │
       │                      │  7. Update Job       │
       │                      │     status: ACCEPTED │
       │                      │                      │
       │                      │  8. Update Assignment│
       │                      │     status: ASSIGNED │
       │                      │                      │
       │  9. Broadcast Updates│                      │
       │◀─────────────────────│                      │
       │   (job:progress:     │                      │
       │    updated)          │                      │
       │                      │                      │
```

## Status Flow

### Job Status Transitions

```
UNASSIGNED → OFFERED → ACCEPTED → ON_THE_WAY → ARRIVED → STARTED → COMPLETED → FINISHED
```

### Assignment Status Transitions

```
OFFERED → ASSIGNED
```

## Detailed Steps

### Step 1: Dispatcher Assigns Job

**Location:** `/Applications/A_B_TAXI/frontend/dispatch/src/components/jobs/JobBoard.tsx`

```typescript
const handleAssignDriver = async (jobId: string, driverId: string) => {
  // Show confirmation modal
  setShowConfirmModal(true);
  setPendingAssignment({...});

  // On confirmation
  await assignDriver(jobId, driverId);
};
```

**API Call:** `POST /api/dispatch/jobs/:jobId/assign`

```json
{
  "driverId": "driver-uuid",
  "status": "OFFERED"
}
```

### Step 2: Backend Creates Assignment

**Location:** `/Applications/A_B_TAXI/backend/services/jobService.js`

```javascript
async assignDriver(jobId, driverId, assignedBy, io = null) {
  // Create assignment with OFFERED status
  const assignment = await prisma.assignment.create({
    data: {
      jobId: jobId,
      driverId,
      status: 'OFFERED',  // Initial status
      assignedAt: new Date(),
      assignedBy,
    }
  });

  // Update job status to OFFERED
  await prisma.job.update({
    where: { id: jobId },
    data: {
      status: 'OFFERED',
      assignedDriverId: driverId,
      updatedAt: new Date(),
    }
  });

  // Emit Socket.IO event
  io.of('/driver').to(`driver_${driverId}`).emit('job_assigned', jobData);
}
```

### Step 3: Driver Receives Job

**Location:** `/Applications/A_B_TAXI/mobile/driver-app-v1/src/context/JobContext.tsx`

```typescript
useEffect(() => {
  const socket = ensureDriverSocket();
  if (!socket || !driver?.id) return;

  const handleJobAssigned = (data: any) => {
    // Play notification sound
    playJobNotificationSound();

    // Set incoming job
    setIncomingJob({
      ...data,
      status: "INCOMING",
      autoRejectAt: new Date(Date.now() + 30000).toISOString(),
    });

    // Navigate to JobOfferScreen
    navigation.navigate("JobOffer", { job: data });
  };

  socket.on("job_assigned", handleJobAssigned);
}, [driver?.id]);
```

### Step 4: Driver Accepts Job

**Location:** `/Applications/A_B_TAXI/mobile/driver-app-v1/src/screens/Jobs/JobOfferScreen.tsx`

```typescript
const handleAccept = useCallback(() => {
  acceptJob(); // Updates local state to ACCEPTED
  updateStatus("ACCEPTED"); // Emits job progress
  navigation.navigate("JobProgress");
}, [acceptJob, navigation, updateStatus]);
```

### Step 5: Backend Updates Status

**Location:** `/Applications/A_B_TAXI/backend/socket-handlers/enhancedDriverStatusHandlers.js`

```javascript
socket.on("driver:job:progress", async (payload = {}) => {
  const { jobId, progressStatus } = payload;

  // Update job status
  await prisma.job.update({
    where: { id: jobId },
    data: {
      status: progressStatus, // ACCEPTED
      lastProgressUpdate: new Date(),
    },
  });

  // Update assignment status when driver accepts
  if (String(progressStatus).toUpperCase() === "ACCEPTED") {
    await prisma.assignment.updateMany({
      where: {
        jobId,
        driverId,
        status: "OFFERED",
      },
      data: {
        status: "ASSIGNED", // Changes from OFFERED to ASSIGNED
        acceptedAt: new Date(),
        updatedAt: new Date(),
      },
    });
  }

  // Broadcast to dispatch
  dispatchNamespace.emit("job:progress:updated", {
    jobId,
    status: progressStatus,
    driverId,
  });
});
```

### Step 6: Dispatch Updates UI

**Location:** `/Applications/A_B_TAXI/frontend/dispatch/src/hooks/useDispatchController.ts`

```typescript
const handleJobProgressUpdated = (payload: any) => {
  if (!payload?.jobId) return;

  // Refresh jobs to get updated status
  fetchJobs();
  fetchJobCounters();
};
```

## Database Schema

### Job Table

```sql
CREATE TABLE Job (
  id TEXT PRIMARY KEY,
  status TEXT NOT NULL,  -- UNASSIGNED, OFFERED, ACCEPTED, etc.
  assignedDriverId TEXT,
  pickupAddress TEXT,
  dropoffAddress TEXT,
  estimatedPrice DECIMAL,
  createdAt TIMESTAMP DEFAULT NOW(),
  updatedAt TIMESTAMP DEFAULT NOW(),
  FOREIGN KEY (assignedDriverId) REFERENCES User(id)
);
```

### Assignment Table

```sql
CREATE TABLE Assignment (
  id TEXT PRIMARY KEY,
  jobId TEXT NOT NULL,
  driverId TEXT NOT NULL,
  status TEXT NOT NULL,  -- OFFERED, ASSIGNED, CANCELLED
  assignedAt TIMESTAMP DEFAULT NOW(),
  acceptedAt TIMESTAMP,
  assignedBy TEXT,
  updatedAt TIMESTAMP DEFAULT NOW(),
  FOREIGN KEY (jobId) REFERENCES Job(id),
  FOREIGN KEY (driverId) REFERENCES User(id),
  FOREIGN KEY (assignedBy) REFERENCES User(id)
);
```

## Status Mappings

### Frontend (Dispatch Panel)

```typescript
// /Applications/A_B_TAXI/frontend/dispatch/src/hooks/useDispatchController.ts

const JOB_STATUS_MAP: Record<string, JobStatus> = {
  pending: "UNASSIGNED",
  rejected: "UNASSIGNED",
  sending: "OFFERED",
  displayed: "OFFERED",
  offered: "OFFERED", // ← Maps backend "offered" to OFFERED
  accepted: "ASSIGNED", // ← Maps backend "accepted" to ASSIGNED
  on_the_way: "ASSIGNED",
  arrived_ready: "ASSIGNED",
  started: "ACTIVE",
  completed: "ACTIVE",
  finished: "FINISHED",
  cancelled: "CANCELLED",
};
```

### Backend Job Progress

```javascript
// /Applications/A_B_TAXI/backend/socket-handlers/enhancedDriverStatusHandlers.js

const jobProgressStatusMap = {
  ACCEPTED: "ROGER", // Driver on way to pickup
  ON_THE_WAY: "ROGER",
  ARRIVED: "ROGER",
  STARTED: "BUSY", // Trip started
  COMPLETED: "AVAILABLE", // Trip completed
};
```

## Socket.IO Events

### 1. job_assigned

**Namespace:** `/driver`
**Room:** `driver_${driverId}`
**Direction:** Backend → Driver App
**Trigger:** Dispatcher assigns job

```json
{
  "id": "job-uuid",
  "jobId": "job-uuid",
  "status": "OFFERED",
  "pickupAddress": "123 Main St",
  "dropoffAddress": "456 Oak Ave",
  "estimatedPrice": 25.5,
  "customerName": "John Doe",
  "customerPhone": "+1234567890"
}
```

### 2. driver:job:progress

**Namespace:** `/driver`
**Direction:** Driver App → Backend
**Trigger:** Driver accepts/rejects/updates job

```json
{
  "jobId": "job-uuid",
  "progressStatus": "ACCEPTED",
  "metrics": {
    "timestamp": "2025-10-22T10:30:00Z"
  }
}
```

### 3. job:progress:updated

**Namespace:** `/dispatch`
**Direction:** Backend → Dispatch Panel
**Trigger:** Job status changes

```json
{
  "jobId": "job-uuid",
  "status": "ACCEPTED",
  "driverId": "driver-uuid",
  "timestamp": "2025-10-22T10:30:00Z"
}
```

## Testing

### Manual Test Steps

1. **Open Dispatch Panel**

   ```
   http://localhost:3006
   ```

2. **Assign Job to Driver**

   - Find UNASSIGNED job
   - Click "Assign..." dropdown
   - Select driver
   - Click "Yes, Assign" in confirmation modal

3. **Verify Dispatch Status**

   - Job should appear in "Offer" tab (status: OFFERED)
   - Job counter should show "Offer 1"

4. **Check Driver App**

   - Driver should see JobOfferScreen with 30-second countdown
   - Sound notification should play

5. **Driver Accepts Job**

   - Click "Accept" button
   - Navigate to JobProgress screen

6. **Verify Dispatch Status Update**
   - Job should move from "Offer" tab to "Assign" tab
   - Job status should show ASSIGNED

### Database Verification

```sql
-- Check job status
SELECT id, status, assignedDriverId, updatedAt
FROM Job
WHERE id = 'job-uuid';

-- Check assignment status
SELECT jobId, driverId, status, assignedAt, acceptedAt
FROM Assignment
WHERE jobId = 'job-uuid'
ORDER BY assignedAt DESC
LIMIT 1;

-- Expected Results After Acceptance:
-- Job.status = 'ACCEPTED'
-- Assignment.status = 'ASSIGNED'
-- Assignment.acceptedAt = <timestamp>
```

### Console Logs

**Backend:**

```
🚨 JobService: Emitting job_assigned to driver_<id> for job <jobId>
✅ Job assignment notification sent to driver <id>
✅ Assignment updated: Job <jobId> accepted by driver <id>
```

**Driver App:**

```
[JobContext] Job assigned received
[JobContext] Playing notification sound
[JobContext] Navigating to JobOfferScreen
[JobContext] Driver accepted job
[JobContext] Emitting job progress: ACCEPTED
```

**Dispatch Panel:**

```
[Dispatch] Received job:progress:updated
[Dispatch] Mapped job for store: { status: 'ASSIGNED', ... }
[Dispatch] Job <jobId> progress: ACCEPTED (driver: <id>)
```

## Error Handling

### Driver Doesn't Accept (30s timeout)

```typescript
// JobOfferScreen.tsx
useEffect(() => {
  if (countdown <= 0) {
    rejectJob(); // Auto-reject
    navigation.goBack();
  }
}, [countdown]);
```

### Driver Rejects Manually

```typescript
const handleReject = useCallback(() => {
  rejectJob(); // Update status to REJECTED
  navigation.goBack();
}, [navigation, rejectJob]);
```

### Backend Validation

```javascript
// Check if driver already has active job
const activeAssignments = await prisma.job.count({
  where: {
    assignedDriverId: driverId,
    status: { in: ["ASSIGNED", "ACCEPTED", "STARTED", "IN_PROGRESS"] },
  },
});

if (activeAssignments > 0) {
  throw new Error("Driver is currently busy with another job");
}
```

## Common Issues & Solutions

### Issue 1: Jobs not appearing in Offer tab

**Cause:** STATUS_QUERY doesn't include "offered"
**Solution:** Add "offered" to STATUS_QUERY in useDispatchController.ts

### Issue 2: Assignment table not updating

**Cause:** Socket handler not updating Assignment when status changes to ACCEPTED
**Solution:** Add prisma.assignment.updateMany in socket handler

### Issue 3: Modal not showing

**Cause:** handleQuickAssign was bypassing confirmation modal
**Solution:** Make handleQuickAssign call handleAssignDriver instead of direct API call

### Issue 4: Driver app not receiving job

**Cause:** Socket.IO not connected or wrong room
**Solution:** Verify Socket.IO connection and ensure driver joins `driver_${driverId}` room

## Files Modified

### Backend

- `/Applications/A_B_TAXI/backend/services/jobService.js`
  - Changed assignment status from `ASSIGNED` to `OFFERED`
  - Changed job status from `ASSIGNED` to `OFFERED`
- `/Applications/A_B_TAXI/backend/routes/dispatch.js`
  - Changed default status from `ASSIGNED` to `OFFERED`
- `/Applications/A_B_TAXI/backend/socket-handlers/enhancedDriverStatusHandlers.js`
  - Added Assignment table update when job status becomes `ACCEPTED`

### Frontend (Dispatch)

- `/Applications/A_B_TAXI/frontend/dispatch/src/store/useDispatchStore.ts`
  - Changed default status from `ASSIGNED` to `OFFERED`
- `/Applications/A_B_TAXI/frontend/dispatch/src/services/jobService.ts`
  - Changed default status from `ASSIGNED` to `OFFERED`
- `/Applications/A_B_TAXI/frontend/dispatch/src/hooks/useDispatchController.ts`
  - Added `offered` to STATUS_QUERY
  - Added `offered: "OFFERED"` mapping to JOB_STATUS_MAP

### Mobile (Driver App)

- `/Applications/A_B_TAXI/mobile/driver-app-v1/src/context/JobContext.tsx`
  - Simplified acceptJob to use emitJobProgress for status update

## Next Steps

1. **Test the complete flow** end-to-end
2. **Monitor console logs** for any errors
3. **Verify database updates** after each step
4. **Add analytics** for job acceptance rate
5. **Implement retry logic** for failed Socket.IO emissions

## Related Documentation

- [Socket.IO Setup Guide](./SOCKET_SETUP.md)
- [Testing Guide](./TESTING_GUIDE_JOB_ASSIGNMENT.md)
- [Database Schema](./DATABASE_SCHEMA.md)
