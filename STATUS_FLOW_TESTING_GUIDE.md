# Status Flow Testing Guide

## Quick Start

Run the complete test suite:

```bash
cd /Applications/A_B_TAXI/backend
node tests/statusFlow/runAllTests.js
```

## Test Files

### 1. jobStatusFlowSimulator.js

**Purpose**: Tests database state transitions directly  
**What it verifies**:

- Complete job lifecycle (UNASSIGNED → COMPLETED)
- Rejection flow (job returns to UNASSIGNED, driver to AVAILABLE)
- Cancellation flow
- No-show flow
- Race condition prevention (immediate OFFERED status)

**Usage**:

```bash
node tests/statusFlow/jobStatusFlowSimulator.js
```

**Requirements**:

- Test company in database
- Test driver in database
- Test customer in database

### 2. socketEventSimulator.js

**Purpose**: Tests real-time socket events  
**What it verifies**:

- Socket event emission and reception
- Real-time status updates
- Driver and dispatch panel synchronization

**Usage**:

1. Update credentials in the file (testDriver, testDispatcher)
2. Run: `node tests/statusFlow/socketEventSimulator.js`

**Requirements**:

- Running backend server
- Valid authentication tokens
- Socket.IO server active

### 3. runAllTests.js

**Purpose**: Orchestrates all tests and provides manual test checklist  
**What it does**:

- Runs database tests automatically
- Provides frontend manual test instructions
- Summarizes all test results

**Usage**:

```bash
node tests/statusFlow/runAllTests.js
```

## Manual Frontend Tests

### Test 1: Button Functionality

**Issue**: "Proceed to Pickup" button not clickable

**Steps**:

1. Open driver app and log in
2. Accept a job
3. Immediately click "Proceed to Pickup"
4. ✓ Button should respond and change status to ON_THE_WAY

**Fix Applied**: Changed button disabled condition to only disable for duplicate target status

### Test 2: Live Metrics Visibility

**Issue**: Live Metrics showing during pickup phase

**Steps**:

1. Accept job → Metrics should NOT show
2. Proceed to Pickup → Metrics should NOT show
3. Mark Arrived → Metrics should NOT show
4. Start Ride → Metrics SHOULD show

**Fix Applied**: Wrapped metrics in `{isRideActive ? ... : null}` conditional

### Test 3: Job Rejection

**Issue**: Rejected jobs not returning to UNASSIGNED

**Steps**:

1. Dispatcher creates job
2. Driver receives offer
3. Driver rejects (or timeout)
4. ✓ Job status should be UNASSIGNED
5. ✓ Job assignedDriverId should be NULL
6. ✓ Driver status should be AVAILABLE
7. ✓ Job appears in other drivers' lists

**Fix Applied**: Backend converts REJECTED to UNASSIGNED and clears assignedDriverId

### Test 4: Race Condition Prevention

**Issue**: Multiple drivers could claim same job

**Steps**:

1. Two drivers logged in and nearby
2. Dispatcher creates job
3. Both drivers see job
4. First driver accepts
5. ✓ Job disappears from second driver immediately
6. ✓ Second driver gets error if they try to accept

**Fix Applied**: Immediate OFFERED status update at start of claimJob

## Status Flow Maps

### Job Status Flow

```
UNASSIGNED → OFFERED → ASSIGNED → ON_THE_WAY → ARRIVED → STARTED → IN_PROGRESS → COMPLETED
                ↓
            REJECTED (→ UNASSIGNED)
            CANCELLED
            NOSHOW
```

### Driver Status Flow

```
AVAILABLE ↔ ROGER ↔ BUSY → AVAILABLE
```

### Status Mappings

| Job Status  | Driver Status | Notes                              |
| ----------- | ------------- | ---------------------------------- |
| UNASSIGNED  | AVAILABLE     | Job available, driver free         |
| OFFERED     | AVAILABLE     | Job offered but not accepted       |
| ASSIGNED    | ROGER         | Driver accepted, heading to pickup |
| ON_THE_WAY  | ROGER         | Driver en route to pickup          |
| ARRIVED     | ROGER         | Driver at pickup location          |
| STARTED     | BUSY          | Passenger in vehicle               |
| IN_PROGRESS | BUSY          | Ride active                        |
| COMPLETED   | AVAILABLE     | Ride finished, driver free         |
| REJECTED    | AVAILABLE     | Driver rejected, job unassigned    |
| CANCELLED   | AVAILABLE     | Job cancelled, driver free         |

## Files Modified

### Frontend (React Native Driver App)

- **JobProgressScreen.tsx**
  - Line 187: Button disabled condition
  - Lines 240-262: Live Metrics conditional rendering

### Backend

- **socket-handlers/enhancedDriverStatusHandlers.js**

  - Lines 1032-1067: job:progress:update handler
  - Line 1051: REJECTED → UNASSIGNED conversion

- **services/jobService.js**
  - Lines 880-970: claimJob method
  - Lines 945-952: Immediate OFFERED status update

## Troubleshooting

### Database tests fail

1. Check Prisma connection
2. Verify test data exists (company, driver, customer)
3. Check database constraints

### Button still not clickable

1. Check React Native debugger for pendingAction state
2. Verify JobContext is updating status
3. Check socket events are reaching frontend

### Live Metrics still showing

1. Verify isRideActive calculation
2. Check job status in JobContext
3. Ensure conditional rendering is correct

### Rejection not working

1. Check enhancedDriverStatusHandlers.js line 1051
2. Verify socket event is being emitted
3. Check database job status after rejection

### Race condition persists

1. Check jobService.js lines 945-952
2. Verify job status updates immediately
3. Check socket events fire before assignment

## Next Steps

1. Run `runAllTests.js` to verify database behavior
2. Complete manual frontend tests using checklist
3. If issues persist, check specific file/line from troubleshooting
4. For socket issues, run socketEventSimulator.js with real credentials
