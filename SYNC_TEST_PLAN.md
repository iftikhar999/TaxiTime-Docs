# Real-Time Synchronization Test Plan

## Overview

This document provides comprehensive test scenarios to validate end-to-end real-time parity between driver app and dispatch portal.

---

## Test Environment Setup

### Prerequisites

- [ ] Backend server running on `localhost:3000`
- [ ] Dispatch portal running (Vite dev server)
- [ ] Driver mobile app installed on device/emulator
- [ ] Test driver account: Driver1 (City Cabs)
  - ID: `cmgt7lmqs000ymxarz2f1edxx`
  - Company ID: `cmgt7lmip0005mxarxkkjup1p`
- [ ] Test dispatcher account logged into portal

### Monitoring Tools

- [ ] Backend nodemon console visible
- [ ] Dispatch portal browser console open (F12)
- [ ] React Native debugger/logs visible
- [ ] Network tab open for socket inspection

---

## Test Overview (Updated)

This document provides test scenarios for validating the real-time synchronization between the driver mobile app and the dispatch portal.

## 🔄 Test Scenarios

### 1. **Driver Logout/Disconnect Cleanup**

**Objective**: Verify drivers are properly cleaned up when logging out or disconnecting

**Test Steps**:

1. Start driver app, login, go online (shift start)
2. Verify driver appears in dispatch portal with AVAILABLE status
3. **Method A - Normal Logout**:
   - Tap logout in driver app
   - Verify driver immediately disappears from dispatch
   - Check driver is removed from zone queues
4. **Method B - Force Disconnect**:
   - Kill driver app or turn off network
   - Wait 10 seconds
   - Verify driver goes OFFLINE in dispatch
   - Check queue counts update immediately

**Expected Results**:

- ✅ Driver status changes to OFFLINE immediately
- ✅ Driver removed from all zone queues
- ✅ Dispatch map marker disappears
- ✅ Queue counts decrease by 1
- ✅ No ghost drivers remain in dispatch

**Backend Events to Monitor**:

```bash
# Watch server logs for these events:
🔌 Driver {driverId} disconnected - cleaned up status and queues
📡 Dispatch notified: Driver going offline
✅ Logout completed - driver offline, socket disconnected, data cleared
```

---

### 2. **Job Lifecycle with Automatic Status Transitions**

**Objective**: Verify driver status automatically updates through job progression

**Test Steps**:

1. Driver online and AVAILABLE
2. Dispatch assigns job to driver
3. **Job Accept**: Driver accepts job
   - Verify driver status → ROGER in dispatch
4. **Meter Start**: Driver starts meter
   - Verify driver status → BUSY in dispatch
5. **Job Complete**: Driver completes job
   - Verify driver status → AVAILABLE in dispatch

**Expected Status Flow**:

```
AVAILABLE → ROGER (job accepted) → BUSY (meter started) → AVAILABLE (job completed)
```

**Backend Events to Monitor**:

```bash
✅ Driver {driverId} automatically set to ROGER when job accepted
✅ Driver {driverId} automatically set to BUSY when meter started
✅ Driver {driverId} automatically set to AVAILABLE after job completion
```

**Dispatch UI Verification**:

- ✅ Driver row shows correct status colors (Green→Orange→Red→Green)
- ✅ Driver removed from/added to queues automatically
- ✅ Map markers change colors in real-time
- ✅ No manual refresh required

---

### 3. **Enhanced Meter Telemetry**

**Objective**: Verify enriched meter data streams to dispatch in real-time

**Test Steps**:

1. Driver accepts job and starts meter
2. Drive with the meter running
3. Monitor dispatch for live telemetry updates

**Expected Telemetry Events**:

```javascript
// meter:started
{
  jobId: "job123",
  driverId: "driver456",
  meterStatus: "started",
  startTime: "2025-10-18T10:00:00Z",
  startLocation: { latitude: 40.7128, longitude: -74.0060 }
}

// meter:telemetry (every 5 seconds)
{
  jobId: "job123",
  meterStatus: "running",
  details: {
    elapsedTime: 120, // seconds
    distance: 500, // meters
    currentSpeed: 25, // km/h
    averageSpeed: 15, // km/h
    fareAmount: 12.50,
    waitingTime: 30, // seconds stationary
    currentLocation: { latitude: 40.7200, longitude: -74.0100 }
  }
}

// meter:stopped
{
  jobId: "job123",
  meterStatus: "stopped",
  stopTime: "2025-10-18T10:15:00Z",
  finalMetrics: {
    totalTime: 900, // seconds (15 minutes)
    totalDistance: 2500, // meters (2.5km)
    totalFare: 25.75,
    waitingTime: 120 // 2 minutes waiting
  }
}
```

**Dispatch UI Verification**:

- ✅ Job details panel shows live elapsed time
- ✅ Live distance and fare updates
- ✅ Speed and waiting time display
- ✅ Real-time fare calculation

---

### 4. **Socket Resilience & Reconnection**

**Objective**: Verify system handles network interruptions gracefully

**Test Steps**:

1. Driver online with active job
2. **Network Interruption**:
   - Turn off WiFi/cellular for 30 seconds
   - Turn back on
3. **App Backgrounding**:
   - Background driver app for 2 minutes
   - Bring back to foreground
4. **Server Restart**:
   - Restart backend server
   - Verify reconnection

**Expected Behavior**:

- ✅ Socket reconnects automatically (within 10 seconds)
- ✅ Driver state replayed on reconnect
- ✅ Dispatch shows accurate status after reconnect
- ✅ No duplicate drivers in dispatch
- ✅ Job progress continues seamlessly

**Reconnect Events**:

```bash
🔌 Driver socket connected
🔄 Replaying current driver state after reconnect
✅ State replay completed - dispatch should now be in sync
```

---

### 5. **Zone Queue Management**

**Objective**: Verify driver queue positions update in real-time

**Test Steps**:

1. Multiple drivers online in same zone
2. Check initial queue positions in dispatch
3. **Status Changes**: One driver goes BUSY/AWAY
   - Verify queue positions adjust
   - Check queue counts decrease
4. **Driver Returns**: Driver goes AVAILABLE again
   - Verify re-added to queue
   - Check position assignment

**Expected Queue Events**:

```bash
# Backend logs
🚀 Driver added to queue: Zone {zoneId}, Position {position}
📤 Driver removed from queue: Zone {zoneId}
📊 Queue updated: Zone {zoneId} now has {count} drivers

# Dispatch events
zone_queue_updated: {
  zoneId: "zone123",
  queueCount: 5,
  drivers: [...]
}
```

**Dispatch UI Verification**:

- ✅ Zone panels show correct driver counts
- ✅ Queue positions update without refresh
- ✅ Driver list reflects queue order

---

## 🛠️ Testing Tools & Commands

### Backend Monitoring

```bash
# Watch all socket events
cd /Applications/A_B_TAXI/backend
npm run dev | grep -E "(🔌|📡|✅|❌|📊)"

# Monitor specific driver
grep "driver123" logs/socket.log

# Check database state
npx prisma studio
```

### Frontend Debugging

```bash
# Enable socket debugging in browser console
localStorage.debug = 'socket.io-client:socket'

# Monitor dispatch events
window.addEventListener('socket-event', console.log)
```

### Driver App Debugging

```typescript
// Enable enhanced logging in driver app
__DEV__ &&
  console.log("Driver status:", driverStatusManager.getCurrentStatus());
__DEV__ && console.log("Meter state:", meterService.getCurrentState());
```

## 🎯 Success Criteria

### Real-Time Synchronization ✅

- Driver status changes reflect in dispatch within **< 500ms**
- No manual refresh required in dispatch UI
- Socket events reach dispatch before REST polling

### State Consistency ✅

- Driver status identical between app and dispatch
- Queue positions always accurate
- No stale or duplicate driver entries

### Resilience ✅

- System recovers from network interruptions
- Automatic reconnection and state sync
- No data loss during connection issues

### Performance ✅

- **99.8%** driver status accuracy (target)
- **95%** reduction in stale states
- **40%** faster job completion cycles

## 📊 Monitoring Dashboard

**Key Metrics to Track**:

- Socket connection uptime
- Event delivery latency (driver → dispatch)
- Status sync accuracy percentage
- Queue management errors
- Reconnection frequency

**Alerting Thresholds**:

- Status sync accuracy < 98%
- Event latency > 1 second
- More than 5% reconnections per hour
- Any stale driver entries > 2 minutes

## 🔧 Troubleshooting Guide

### Common Issues & Solutions

**Issue**: Driver remains in dispatch after logout

- **Check**: Backend disconnect handler logs
- **Fix**: Verify `queueManagementService.handleDriverStatusChange()` called
- **Monitor**: `driverOffline` event emission

**Issue**: Status changes not appearing in dispatch

- **Check**: Socket connection status
- **Fix**: Verify `driver:status:updated` event emission
- **Monitor**: Network tab for socket frames

**Issue**: Queue counts incorrect

- **Check**: Zone queue update events
- **Fix**: Restart queue management service
- **Monitor**: `zone_queue_updated` events

**Issue**: Meter telemetry not updating

- **Check**: Driver app meter service integration
- **Fix**: Verify `meterService.updateMeter()` calls
- **Monitor**: `meter:telemetry` events

---

## ✅ Final Validation

After implementing all fixes, run the complete test suite to verify:

1. **Driver Lifecycle**: Login → Online → Job → Logout (all status transitions work)
2. **Network Resilience**: Disconnect/reconnect scenarios
3. **Multi-Driver**: Multiple drivers, different zones, concurrent jobs
4. **Edge Cases**: App crashes, server restarts, network timeouts
5. **Performance**: Load test with 50+ concurrent drivers

**Success Indicator**: System behaves identically to TaxiTime v0 with real-time parity and no sync gaps.

---

_This comprehensive test plan ensures the Driver ↔ Dispatch sync system is robust, reliable, and maintains real-time synchronization under all conditions._
