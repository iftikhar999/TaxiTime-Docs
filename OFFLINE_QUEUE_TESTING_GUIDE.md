# Offline Queue Testing Guide

**Purpose**: Validate the offline event queue implementation  
**Feature**: Phase 3 - Offline Event Queue  
**File**: `/mobile/driver-app-v1/src/services/offlineEventQueue.ts`

---

## 🎯 Testing Objectives

1. ✅ Verify events queue when offline
2. ✅ Verify events replay on reconnection
3. ✅ Verify queue persists across app restarts
4. ✅ Verify max queue size enforcement (500 events)
5. ✅ Verify event expiry (1 hour TTL)
6. ✅ Verify retry logic (3 attempts per failed event)
7. ✅ Verify deduplication prevents duplicate events

---

## 📋 Test Scenarios

### Test 1: Basic Queue Functionality ⭐ CRITICAL

**Objective**: Verify events queue when offline and replay on reconnection

**Steps**:

```bash
1. Start driver app with network enabled
2. Login as driver
3. Open React Native debugger console
4. Enable airplane mode on device/simulator
5. Perform actions:
   - Change status to AWAY
   - Change status to AVAILABLE
   - Move location (GPS updates)
6. Check logs for: "📥 Event queued (offline)"
7. Disable airplane mode
8. Check logs for:
   - "🟢 Socket connected - processing offline queue"
   - "📤 Replayed X queued events"
9. Open dispatch portal
10. Verify all status/location updates appear
```

**Expected Results**:

- ✅ Each action while offline shows "Event queued"
- ✅ On reconnection, all events replay
- ✅ Dispatch portal receives all updates
- ✅ No data loss

**Console Output Example**:

```
📥 Event queued (offline): driver:status:update
📥 Event queued (offline): driver:status:update
📥 Event queued (offline): driver:location:update
🟢 Socket connected - processing offline queue
🔄 Processing 3 queued events...
✅ Replayed: driver:status:update (status)
✅ Replayed: driver:status:update (status)
✅ Replayed: driver:location:update (location)
📤 Replayed 3 queued events
```

---

### Test 2: Queue Persistence Across App Restarts ⭐ CRITICAL

**Objective**: Verify queue survives app force quit

**Steps**:

```bash
1. Start driver app
2. Enable airplane mode
3. Perform multiple actions:
   - Change status 3 times
   - Move location (wait for 3 GPS updates)
   - Accept a test job (if available)
4. Verify "Event queued" appears in logs (6+ events)
5. Force close app (swipe away from app switcher)
6. Re-open app (still in airplane mode)
7. Check logs for: "📦 Loaded X queued events from storage"
8. Disable airplane mode
9. Wait for connection
10. Verify all queued events replay
```

**Expected Results**:

- ✅ Queue persists after force quit
- ✅ All 6+ events still in queue on restart
- ✅ Events replay when back online
- ✅ No data loss

**AsyncStorage Inspection** (React Native Debugger):

```javascript
import AsyncStorage from "@react-native-async-storage/async-storage";

// Check queue before force quit
AsyncStorage.getItem("@driver_event_queue").then((queue) => {
  const events = JSON.parse(queue || "[]");
  console.log(`Queue size: ${events.length}`);
  console.log("Events:", events);
});

// After restart (still offline)
AsyncStorage.getItem("@driver_event_queue").then((queue) => {
  const events = JSON.parse(queue || "[]");
  console.log(`Queue survived restart: ${events.length} events`);
});
```

---

### Test 3: Max Queue Size Enforcement

**Objective**: Verify oldest events are dropped when queue exceeds 500

**Setup**: This requires generating >500 events. Use a script:

**Test Script** (create in driver app):

```typescript
// /mobile/driver-app-v1/src/test-scripts/testMaxQueue.ts
import { offlineEventQueue } from "../services/offlineEventQueue";

export const testMaxQueue = async () => {
  console.log("🧪 Testing max queue size (500 events)...");

  // Generate 600 events
  for (let i = 1; i <= 600; i++) {
    await offlineEventQueue.enqueue({
      type: "status",
      eventName: "driver:status:update",
      payload: { status: "AVAILABLE", testId: i },
    });

    if (i % 100 === 0) {
      console.log(`Generated ${i} events...`);
    }
  }

  const status = offlineEventQueue.getStatus();
  console.log(`✅ Queue size after 600 events: ${status.queueSize}`);
  console.log(`Expected: 500 (oldest 100 dropped)`);

  // Verify oldest events were dropped
  if (status.queueSize === 500) {
    console.log("✅ Max queue size enforcement working!");
  } else {
    console.error(`❌ Queue size is ${status.queueSize}, expected 500`);
  }
};
```

**Steps**:

```bash
1. Enable airplane mode
2. Run testMaxQueue() script
3. Check logs for:
   - "⚠️ Event queue exceeded max size (500), removing oldest"
   - "Queue size after 600 events: 500"
4. Verify oldest 100 events (testId: 1-100) were dropped
5. Verify newest 500 events (testId: 101-600) remain
```

**Expected Results**:

- ✅ Queue never exceeds 500 events
- ✅ Oldest events are dropped first (FIFO)
- ✅ Warning logged when limit reached

---

### Test 4: Event Expiry (1 Hour TTL)

**Objective**: Verify events older than 1 hour are auto-discarded

**Note**: This test requires time manipulation or patience 😅

**Manual Test** (requires 1+ hour wait):

```bash
1. Enable airplane mode
2. Generate 10 events (status changes, location updates)
3. Leave app offline for 61 minutes
4. Re-enable network
5. Check logs for: "⏰ Skipping expired event"
6. Verify 0 events replayed
```

**Simulated Test** (modify event timestamps):

```javascript
// React Native Debugger console
import AsyncStorage from "@react-native-async-storage/async-storage";

// Manually modify event timestamps to be old
AsyncStorage.getItem("@driver_event_queue").then((queue) => {
  const events = JSON.parse(queue || "[]");
  const oldEvents = events.map((event) => ({
    ...event,
    timestamp: Date.now() - 2 * 60 * 60 * 1000, // 2 hours ago
  }));
  AsyncStorage.setItem("@driver_event_queue", JSON.stringify(oldEvents));
  console.log("✅ Set all events to 2 hours old");
});

// Restart app, go online
// Expected: All events discarded as expired
```

**Expected Results**:

- ✅ Events older than 1 hour are not replayed
- ✅ Log shows "Skipping expired event"
- ✅ Old events removed from queue

---

### Test 5: Retry Logic (Failed Events)

**Objective**: Verify failed events retry up to 3 times

**Setup**: Requires backend modification to reject events

**Backend Mock Handler** (temporary test code):

```javascript
// /backend/socket-handlers/enhancedDriverStatusHandlers.js
// Add temporary rejection logic

socket.on("driver:status:update", async (payload) => {
  // Reject events with status "TEST_REJECT"
  if (payload.status === "TEST_REJECT") {
    console.log("❌ Rejecting test event");
    socket.emit("error", { message: "Test rejection" });
    return;
  }

  // Normal handling...
});
```

**Steps**:

```bash
1. Deploy backend with rejection logic
2. Start driver app (online)
3. Change status to custom "TEST_REJECT" value
4. Check logs for:
   - "❌ Failed to replay event... (attempt 1/3)"
   - "❌ Failed to replay event... (attempt 2/3)"
   - "❌ Failed to replay event... (attempt 3/3)"
   - "❌ Event failed after 3 attempts, discarding"
5. Verify event is removed from queue after 3 failures
```

**Expected Results**:

- ✅ Failed events retry automatically
- ✅ Max 3 retry attempts per event
- ✅ After 3 failures, event is discarded
- ✅ Queue continues processing remaining events

---

### Test 6: Deduplication

**Objective**: Verify duplicate events are not queued twice

**Steps**:

```bash
1. Enable airplane mode
2. Change status to AWAY (generates event ID: "status_AWAY_123")
3. Wait 1 second
4. Change status to AWAY again (same status, same ID)
5. Check queue size
6. Expected: Only 1 event in queue (duplicate rejected)
```

**Code to Verify**:

```javascript
// React Native Debugger
import { offlineEventQueue } from "./services/offlineEventQueue";

const status = offlineEventQueue.getStatus();
console.log(`Queue size: ${status.queueSize}`);
// Expected: 1 (not 2)
```

**Expected Results**:

- ✅ Duplicate events (same ID) are rejected
- ✅ Log shows: "Event already in queue, skipping duplicate"
- ✅ Queue size stays at 1

---

### Test 7: Real-World Scenario (Tunnel/Subway)

**Objective**: Simulate real-world taxi operation in tunnel

**Scenario**: Driver accepts job, enters tunnel (loses signal), completes trip, exits tunnel

**Steps**:

```bash
1. Start driver app (online)
2. Accept a test job
3. Emit ROGER status (job accepted)
4. Enable airplane mode (entering tunnel)
5. Emit following events while offline:
   - driver:location:update (3-4 GPS updates)
   - job:progress:update (status: ARRIVED)
   - job:progress:update (status: STARTED)
   - meter:telemetry (2-3 updates)
   - job:progress:update (status: COMPLETED)
6. Disable airplane mode (exiting tunnel)
7. Verify all events replay in order
8. Check dispatch portal:
   - Driver location updated
   - Job progressed through all statuses
   - Meter telemetry shows ride data
   - Job marked as completed
```

**Expected Results**:

- ✅ All 10+ events queue successfully
- ✅ Events replay in correct order
- ✅ Dispatch portal shows complete job history
- ✅ No data loss, no skipped status transitions

---

## 🛠️ Debugging Tools

### AsyncStorage Inspector

**Check Queue Contents**:

```javascript
import AsyncStorage from "@react-native-async-storage/async-storage";

const inspectQueue = async () => {
  const queue = await AsyncStorage.getItem("@driver_event_queue");
  const events = JSON.parse(queue || "[]");

  console.log(`📦 Queue Size: ${events.length}`);
  console.log("📋 Events:");
  events.forEach((event, index) => {
    console.log(`  ${index + 1}. ${event.eventName} (${event.type})`);
    console.log(`     - ID: ${event.id}`);
    console.log(
      `     - Timestamp: ${new Date(event.timestamp).toLocaleString()}`
    );
    console.log(`     - Retries: ${event.retryCount}`);
  });
};

inspectQueue();
```

### Clear Queue (Reset Test)

```javascript
import AsyncStorage from "@react-native-async-storage/async-storage";

const clearQueue = async () => {
  await AsyncStorage.removeItem("@driver_event_queue");
  console.log("✅ Queue cleared");
};

clearQueue();
```

### Get Queue Status

```javascript
import { offlineEventQueue } from "./services/offlineEventQueue";

const checkStatus = () => {
  const status = offlineEventQueue.getStatus();
  console.log("📊 Queue Status:");
  console.log(`  - Size: ${status.queueSize}`);
  console.log(
    `  - Oldest event: ${
      status.oldestEventAge
        ? Math.round(status.oldestEventAge / 1000) + "s ago"
        : "N/A"
    }`
  );
};

checkStatus();
```

---

## 📊 Test Results Template

Copy and fill out after testing:

```markdown
### Test Results - [Your Name] - [Date]

**Device**: [iPhone 15 Pro / Samsung Galaxy S21 / Simulator]
**OS**: [iOS 17.1 / Android 14]
**App Version**: [v1.0.0]

| Test # | Test Name                    | Status     | Notes                          |
| ------ | ---------------------------- | ---------- | ------------------------------ |
| 1      | Basic Queue Functionality    | ✅ Pass    | All events replayed            |
| 2      | Queue Persistence            | ✅ Pass    | Survived force quit            |
| 3      | Max Queue Size               | ✅ Pass    | Limited to 500 events          |
| 4      | Event Expiry                 | ⏳ Pending | Requires 1+ hour wait          |
| 5      | Retry Logic                  | ✅ Pass    | Retried 3 times then discarded |
| 6      | Deduplication                | ✅ Pass    | Duplicates rejected            |
| 7      | Real-World Scenario (Tunnel) | ✅ Pass    | Complete job flow worked       |

**Overall Status**: ✅ All critical tests passed

**Issues Found**: [None / List any issues]

**Recommendations**: [Any suggestions for improvement]
```

---

## 🚨 Known Issues & Workarounds

### Issue 1: React Native Debugger Pauses Queue

**Problem**: When React Native debugger is open, timers may pause  
**Workaround**: Test on physical device without debugger attached

### Issue 2: Simulator Airplane Mode

**Problem**: iOS Simulator doesn't have airplane mode  
**Workaround**: Disable network in Mac system preferences or use Charles Proxy to block traffic

### Issue 3: AsyncStorage Slow on Android

**Problem**: Large queues (500 events) may take 1-2s to persist  
**Impact**: Minimal - persistence happens in background  
**Workaround**: None needed, expected behavior

---

## ✅ Test Sign-Off

After completing all tests, document results and sign off:

```
✅ Tested By: [Your Name]
✅ Date: [Date]
✅ Device: [Device/Simulator]
✅ All Tests Passed: [Yes/No]
✅ Ready for Production: [Yes/No]
✅ Notes: [Any additional notes]
```

---

## 📚 Related Documentation

- **Implementation**: `/docs/PHASE_3_OFFLINE_QUEUE_COMPLETE.md`
- **Progress Tracker**: `/docs/PROGRESS_TRACKER.md`
- **Master Plan**: `/docs/REALTIME_PARITY_IMPLEMENTATION_PLAN.md`
- **Code**: `/mobile/driver-app-v1/src/services/offlineEventQueue.ts`

---

**Created By**: GitHub Copilot Agent  
**Date**: 19 October 2025  
**Version**: 1.0
