# Real-Time Synchronization Testing Guide

## 🎯 Purpose

This guide provides step-by-step instructions for testing the complete real-time WebSocket synchronization across all applications in the A&B Taxi platform.

**Status**: ✅ All components implemented and ready for testing  
**Date**: October 10, 2025

---

## 📋 Pre-Testing Checklist

### 1. Backend Server Running

```bash
cd /Applications/A_B_TAXI/backend
ps aux | grep "node.*server.js" | grep -v grep
# Should show server.js process running
```

If not running:

```bash
cd /Applications/A_B_TAXI/backend
npm start
# OR
nodemon server.js
```

### 2. Check Backend WebSocket Configuration

```bash
grep -A 10 "Socket.IO server running" /Applications/A_B_TAXI/backend/server.js
```

Should show:

- Driver namespace: `/driver`
- Dispatch namespace: `/dispatch`
- Customer namespace: `/customer`

### 3. Owner Panel Running

```bash
cd /Applications/A_B_TAXI/frontend/owner-panel
npm start
```

Access at: `http://localhost:3000`

### 4. Driver App Running

```bash
cd /Applications/A_B_TAXI/DriverAppTemp
npm start
# Then press 'i' for iOS simulator or 'a' for Android
```

---

## 🧪 Test Scenarios

### Test 1: WebSocket Connection Verification

#### Driver App Connection

1. Open Driver App on simulator
2. Login as driver (see credentials below)
3. Check React Native debugger console:
   ```javascript
   ✅ WebSocket connected
   ```

#### Owner Panel Connection

1. Open Owner Panel in browser
2. Login as owner
3. Open browser console (F12):
   ```javascript
   Socket connected: true
   Socket ID: [unique-id]
   ```

#### Backend Verification

```bash
tail -f /Applications/A_B_TAXI/backend/backend.log | grep -E "(User connected|disconnected)"
```

Should show:

```
User connected: [socket-id]
```

**Expected Result**: ✅ All three components connected to WebSocket

---

### Test 2: Meter Started Event

**Flow**: Driver App → Backend → Owner Panel

#### Steps:

1. **Driver App**: Accept a job and navigate to passenger location
2. **Driver App**: Tap "Start Trip"
3. **Observe**:
   - Driver App meter starts counting
   - Backend logs show: `[Meter Started] Job: [job-id]`
   - Owner Panel shows notification: "Meter Started"

#### Verification Commands:

```bash
# Backend logs
tail -f /Applications/A_B_TAXI/backend/backend.log | grep "meter:started"

# Should show:
# [Meter Started] Job: abc123, Driver: driver-id
```

#### Owner Panel Console:

```javascript
window.addEventListener("meterStarted", (e) => {
  console.log("Meter started:", e.detail);
});
```

**Expected Result**: ✅ Owner Panel receives meter:started event within 1 second

---

### Test 3: Meter Update (Real-Time Tracking)

**Flow**: Driver App sends updates every 10 seconds

#### Steps:

1. **Prerequisite**: Meter must be running (Test 2 completed)
2. **Wait**: 10 seconds
3. **Observe**: Owner Panel updates fare in real-time

#### Verification Commands:

```bash
# Backend logs (watch for 30 seconds)
tail -f /Applications/A_B_TAXI/backend/backend.log | grep "meter:update"

# Should show updates every 10 seconds:
# [Meter Update] Job: abc123, Fare: $5.25
# [Meter Update] Job: abc123, Fare: $7.50
# [Meter Update] Job: abc123, Fare: $9.75
```

#### Owner Panel Real-Time Stats:

```javascript
const { realtimeStats } = useWebSocket();
console.log("Active jobs fare:", realtimeStats.activeJobs);
```

**Expected Result**: ✅ Fare updates every 10 seconds on Owner Panel

---

### Test 4: Meter Stopped Event

**Flow**: Driver completes trip → Meter stops → Final fare sent

#### Steps:

1. **Driver App**: Navigate to destination
2. **Driver App**: Tap "Complete Trip"
3. **Observe**:
   - Meter stops in Driver App
   - Final fare displayed
   - Owner Panel shows "Meter Stopped" with complete breakdown

#### Verification Commands:

```bash
# Backend logs
tail -f /Applications/A_B_TAXI/backend/backend.log | grep "meter:stopped"

# Should show:
# [Meter Stopped] Job: abc123, Total: $25.00
```

#### Expected Meter Data:

```javascript
{
  jobId: 'abc123',
  totalFare: 25.00,
  distanceTraveled: 5.2,
  elapsedTime: 900,
  waitingTime: 60,
  baseFare: 5.00,
  distanceFare: 15.00,
  timeFare: 3.00,
  waitingFare: 1.00,
  surcharge: 1.00
}
```

**Expected Result**: ✅ Complete fare breakdown visible on Owner Panel

---

### Test 5: Payment Collected Event

**Flow**: Driver collects payment → Backend updates DB → Owner Panel earnings update

#### Steps:

1. **Prerequisite**: Trip completed (Test 4)
2. **Driver App**: Navigate to Payment Collection screen
3. **Driver App**: Tap "Cash Payment" (or Card if configured)
4. **Driver App**: Confirm payment
5. **Observe**:
   - Driver App shows success message
   - Owner Panel shows "Payment Collected" notification
   - Total earnings increment

#### Verification Commands:

```bash
# Backend logs
tail -f /Applications/A_B_TAXI/backend/backend.log | grep "payment:collected"

# Should show:
# [Payment Collected] Job: abc123, Amount: $25.00, Method: CASH
```

#### Database Verification:

```javascript
// Run in backend console or script
const job = await prisma.job.findUnique({
  where: { id: "abc123" },
});

console.log({
  paymentMethod: job.paymentMethod, // 'CASH'
  paymentStatus: job.paymentStatus, // 'COMPLETED'
  finalAmount: job.finalAmount, // 25.00
});
```

#### Owner Panel Stats Update:

```javascript
const { realtimeStats } = useWebSocket();
console.log("Total earnings:", realtimeStats.totalEarnings);
// Should increment by $25.00
```

**Expected Result**: ✅ Payment recorded in DB and Owner Panel earnings updated

---

### Test 6: Driver Status Changes

**Flow**: Driver status changes → Broadcast to all panels

#### Test 6A: Driver Goes Online

1. **Driver App**: Tap "Go Online"
2. **Observe**:
   - Driver App shows "Online" status
   - Owner Panel shows driver in "Online Drivers" list
   - Online drivers count increments

#### Test 6B: Driver Accepts Job (Becomes BUSY)

1. **Driver App**: Accept job offer
2. **Observe**:
   - Driver status changes to "BUSY"
   - Owner Panel shows driver as busy with job details

#### Test 6C: Driver Completes Job (Returns to AVAILABLE)

1. **Driver App**: Complete job and collect payment
2. **Observe**:
   - Driver status changes to "AVAILABLE"
   - Owner Panel shows driver as available

#### Test 6D: Driver Goes Offline

1. **Driver App**: Tap "Go Offline"
2. **Observe**:
   - Driver App shows "Offline" status
   - Owner Panel removes driver from "Online Drivers" list
   - Online drivers count decrements

#### Verification Commands:

```bash
# Backend logs
tail -f /Applications/A_B_TAXI/backend/backend.log | grep "driver:status"

# Should show:
# [Driver Status] Driver: driver-id, Status: ONLINE
# [Driver Status] Driver: driver-id, Status: BUSY
# [Driver Status] Driver: driver-id, Status: AVAILABLE
# [Driver Status] Driver: driver-id, Status: OFFLINE
```

**Expected Result**: ✅ All status changes reflected in real-time on Owner Panel

---

## 🔍 Advanced Testing

### Test 7: Multiple Simultaneous Drivers

**Purpose**: Verify system handles multiple concurrent connections

#### Setup:

1. Open 2-3 Driver App instances (multiple simulators or devices)
2. Login with different driver accounts
3. Accept different jobs on each

#### Execute:

1. Start trips on all drivers simultaneously
2. Observe Owner Panel dashboard showing all active trips
3. Complete trips at different times
4. Verify all updates appear correctly

**Expected Result**: ✅ All driver activities tracked independently and accurately

---

### Test 8: Connection Resilience

**Purpose**: Verify reconnection and offline handling

#### Test 8A: Driver App Connection Loss

1. **Driver App**: Start a trip with meter running
2. **Simulate**: Turn off WiFi/data on device
3. **Wait**: 30 seconds
4. **Reconnect**: Turn WiFi/data back on
5. **Observe**:
   - Driver App reconnects automatically
   - Queued meter updates sent to backend
   - Owner Panel receives all missed updates

#### Test 8B: Backend Server Restart

1. **Setup**: Multiple drivers online with active trips
2. **Action**: Restart backend server
   ```bash
   cd /Applications/A_B_TAXI/backend
   pkill -f "node.*server.js"
   npm start
   ```
3. **Observe**:
   - All clients reconnect automatically within 30 seconds
   - No data loss
   - All active trips continue tracking

**Expected Result**: ✅ Automatic reconnection with no data loss

---

### Test 9: Performance Under Load

**Purpose**: Verify system performance with realistic load

#### Simulation:

- 10 online drivers
- 5 active trips with meters running
- Meter updates every 10 seconds
- Location updates every 5 seconds

#### Metrics to Monitor:

```bash
# Backend CPU/Memory
top -pid $(pgrep -f "node.*server.js")

# WebSocket connections
lsof -i :8080 | wc -l

# Message throughput
tail -f /Applications/A_B_TAXI/backend/backend.log | grep -E "(meter|payment)" | wc -l
```

**Expected Performance**:

- CPU usage: < 50%
- Memory: < 500MB
- Message latency: < 100ms
- No dropped connections

---

## 📊 Test Credentials

### Driver Accounts

```javascript
// Driver 1
{
  email: 'driver1@test.com',
  password: 'password123',
  role: 'driver'
}

// Driver 2
{
  email: 'driver2@test.com',
  password: 'password123',
  role: 'driver'
}
```

### Owner Account

```javascript
{
  email: 'owner@test.com',
  password: 'password123',
  role: 'owner'
}
```

_(See DATABASE_SEED_CREDENTIALS.md for complete list)_

---

## 🐛 Troubleshooting

### Issue: Driver App Not Connecting

**Symptoms**:

- WebSocket status shows "disconnected"
- No events received on Owner Panel

**Checks**:

1. Verify backend server is running:

   ```bash
   ps aux | grep "node.*server.js"
   ```

2. Check SOCKET_URL in Driver App:

   ```javascript
   // /DriverAppTemp/src/services/api.js
   export const SOCKET_URL = "http://localhost:8080"; // or your IP
   ```

3. Check auth token:

   ```javascript
   // React Native debugger
   AsyncStorage.getItem("authToken").then(console.log);
   ```

4. Check backend CORS settings:
   ```javascript
   // backend/server.js
   cors: {
     origin: '*', // Allow all for testing
   }
   ```

---

### Issue: Meter Events Not Appearing

**Symptoms**:

- Meter starts but Owner Panel shows nothing
- Backend logs show no meter events

**Checks**:

1. Verify Driver App emits events:

   ```javascript
   // JobTrackingScreen.js
   console.log('Sending meter:started event');
   sendMessage('meter:started', { ... });
   ```

2. Check WebSocketContext provides sendMessage:

   ```javascript
   // JobTrackingScreen.js
   const { sendMessage } = useContext(WebSocketContext);
   console.log("sendMessage available:", !!sendMessage);
   ```

3. Verify backend event handler exists:
   ```bash
   grep "socket.on('meter:started'" /Applications/A_B_TAXI/backend/server.js
   ```

---

### Issue: Owner Panel Not Receiving Events

**Symptoms**:

- Backend logs show events
- Owner Panel doesn't update

**Checks**:

1. Verify WebSocketContext connected:

   ```javascript
   // Owner Panel console
   const { connected } = useWebSocket();
   console.log("Connected:", connected);
   ```

2. Check namespace/room:

   ```javascript
   // Backend - verify dispatch namespace emits
   dispatchNamespace.to(`company_${companyId}`).emit("meter:started", data);
   ```

3. Verify event listener in WebSocketContext:
   ```javascript
   // /frontend/owner-panel/src/contexts/WebSocketContext.js
   socket.on("meter:started", (data) => {
     console.log("Meter started received:", data);
   });
   ```

---

## ✅ Test Results Template

Use this template to document your test results:

```markdown
## Test Session: [Date/Time]

### Environment

- Backend Version: [commit hash]
- Driver App Version: [commit hash]
- Owner Panel Version: [commit hash]

### Test Results

| Test # | Test Name                | Status  | Notes                            |
| ------ | ------------------------ | ------- | -------------------------------- |
| 1      | WebSocket Connection     | ✅ PASS | All clients connected            |
| 2      | Meter Started            | ✅ PASS | Event received in 0.8s           |
| 3      | Meter Update             | ✅ PASS | Updates every 10s                |
| 4      | Meter Stopped            | ✅ PASS | Complete fare data               |
| 5      | Payment Collected        | ✅ PASS | DB updated, earnings incremented |
| 6A     | Driver Goes Online       | ✅ PASS | -                                |
| 6B     | Driver Becomes BUSY      | ✅ PASS | -                                |
| 6C     | Driver Returns AVAILABLE | ✅ PASS | -                                |
| 6D     | Driver Goes Offline      | ✅ PASS | -                                |
| 7      | Multiple Drivers         | ✅ PASS | 3 drivers tested                 |
| 8A     | Connection Loss Recovery | ✅ PASS | Reconnected in 5s                |
| 8B     | Backend Restart          | ✅ PASS | All clients reconnected          |
| 9      | Performance Under Load   | ✅ PASS | CPU 35%, Latency 45ms            |

### Issues Found

- None

### Performance Metrics

- Average message latency: 45ms
- Peak CPU usage: 35%
- Peak memory: 280MB
- Connection success rate: 100%

### Recommendations

- All tests passing, ready for production
```

---

## 🚀 Next Steps After Testing

Once all tests pass:

1. **Code Review**

   - Review all WebSocket event handlers
   - Verify error handling
   - Check security (auth, validation)

2. **Documentation**

   - Update API documentation
   - Create deployment guide
   - Document monitoring strategy

3. **Deployment**

   - Deploy to staging environment
   - Run tests again on staging
   - Monitor for 24 hours
   - Deploy to production

4. **Monitoring**
   - Set up WebSocket metrics
   - Configure alerts for connection issues
   - Monitor message throughput

---

## 📞 Support

If you encounter issues during testing:

1. Check troubleshooting section above
2. Review implementation documentation:
   - `REAL_TIME_SYNC_IMPLEMENTATION_COMPLETE.md`
   - `WEBSOCKET_SYNC_ARCHITECTURE.md`
3. Check backend logs for detailed error messages
4. Verify all components are using the latest code

---

**Last Updated**: October 10, 2025  
**Status**: Ready for Testing ✅
