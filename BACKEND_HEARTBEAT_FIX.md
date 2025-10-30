# Backend Heartbeat Fix - Prisma Model Error

**Date**: 19 October 2025  
**Issue**: Heartbeat handler failing with "Cannot read properties of undefined (reading 'update')"  
**Status**: ✅ FIXED

---

## Problem

The backend was throwing errors when processing heartbeat events from the driver app:

```
Failed to process heartbeat: TypeError: Cannot read properties of undefined (reading 'update')
    at Socket.<anonymous> (/Applications/A_B_TAXI/backend/socket-handlers/enhancedDriverStatusHandlers.js:1161:33)
```

### Root Cause

The heartbeat handler was trying to update a non-existent `Driver` model:

```javascript
// ❌ WRONG - Driver model doesn't exist
await prisma.driver.update({
  where: { id: driverId },
  data: {
    lastHeartbeat: new Date(),
    updatedAt: new Date(),
  },
});
```

**Why it failed**:

1. The Prisma schema doesn't have a `Driver` model
2. Driver information is stored in the `User` model
3. The `User` model doesn't have a `lastHeartbeat` field
4. Active driver sessions are tracked via the `Shift` model

---

## Solution

Updated the heartbeat handler to use the **`Shift` model** instead:

```javascript
// ✅ CORRECT - Update active shift's timestamp
await prisma.shift.updateMany({
  where: {
    driverId,
    endTime: null, // Only update active shifts
  },
  data: {
    updatedAt: new Date(),
  },
});
```

### Why This Works

1. **Shift model exists** and is already used for driver session tracking
2. **`updatedAt` field** automatically updates when modified
3. **Active shifts** are identified by `endTime: null`
4. **No schema changes required** - uses existing fields
5. **Consistent with existing code** - same pattern as shift end handler

---

## File Modified

**File**: `/Applications/A_B_TAXI/backend/socket-handlers/enhancedDriverStatusHandlers.js`  
**Lines**: 1158-1175  
**Change**: Updated `driver:heartbeat` event handler

### Before

```javascript
await prisma.driver.update({
  where: { id: driverId },
  data: {
    lastHeartbeat: new Date(),
    updatedAt: new Date(),
  },
});
```

### After

```javascript
await prisma.shift.updateMany({
  where: {
    driverId,
    endTime: null,
  },
  data: {
    updatedAt: new Date(),
  },
});
```

---

## Testing

### Verify the Fix

1. **Check backend logs** - No more "Failed to process heartbeat" errors
2. **Driver app heartbeat** - Should send every 30 seconds
3. **Backend acknowledgment** - Should receive `server:heartbeat:ack`
4. **Database check**:
   ```sql
   SELECT id, driverId, status, updatedAt
   FROM shifts
   WHERE "endTime" IS NULL
   ORDER BY updatedAt DESC;
   ```
   The `updatedAt` should update every 30 seconds for active drivers

### Expected Logs

**Before (Error)**:

```
✅ Enhanced status handlers initialized for driver cmgt7lmqs000ymxarz2f1edxx
Failed to process heartbeat: TypeError: Cannot read properties of undefined (reading 'update')
```

**After (Success)**:

```
✅ Enhanced status handlers initialized for driver cmgt7lmqs000ymxarz2f1edxx
💓 Heartbeat received from driver cmgt7lmqs000ymxarz2f1edxx
```

---

## Why Not Add lastHeartbeat Field?

While we could add a `lastHeartbeat` field to the schema, the current solution is better because:

1. ✅ **No migration required** - production database unchanged
2. ✅ **Consistent with existing code** - uses Shift model like other handlers
3. ✅ **Simpler** - reuses existing `updatedAt` field
4. ✅ **Sufficient** - shift's `updatedAt` serves the same purpose
5. ✅ **Less storage** - no duplicate timestamp fields

---

## Related Code

### How Heartbeat Works

**Driver App** (every 30 seconds):

```typescript
// /mobile/driver-app-v1/src/services/driverSocket.ts
setInterval(() => {
  if (socket?.connected && authenticated) {
    socket.emit("driver:heartbeat", {
      driverId: currentDriver.id,
      timestamp: Date.now(),
    });
  }
}, 30000); // 30 seconds
```

**Backend Handler**:

```javascript
// /backend/socket-handlers/enhancedDriverStatusHandlers.js
socket.on('driver:heartbeat', async (payload = {}) => {
    // Update active shift timestamp
    await prisma.shift.updateMany({ ... });

    // Send acknowledgment
    socket.emit('server:heartbeat:ack', {
        driverId,
        timestamp: timestampNow(),
    });
});
```

---

## Impact

### Before Fix

- ❌ Heartbeat errors every 30 seconds
- ❌ Backend logs flooded with errors
- ❌ No heartbeat tracking in database
- ❌ Cannot detect stale/disconnected drivers

### After Fix

- ✅ Heartbeats process successfully
- ✅ Clean backend logs
- ✅ Shift timestamps update every 30s
- ✅ Can detect disconnected drivers (stale `updatedAt`)

---

## Future Enhancements (Optional)

If we want dedicated heartbeat tracking, we could:

1. **Add dedicated field to User model**:

   ```prisma
   model User {
     // ... existing fields
     lastHeartbeat DateTime?
   }
   ```

2. **Create dedicated DriverSession model**:
   ```prisma
   model DriverSession {
     id            String   @id @default(cuid())
     driverId      String
     socketId      String
     lastHeartbeat DateTime
     status        String
     // ...
   }
   ```

However, the current solution (using Shift.updatedAt) is **sufficient and simpler**.

---

## Conclusion

✅ **Backend heartbeat errors fixed!**

The heartbeat handler now correctly updates the active shift's timestamp, providing connection health tracking without requiring schema changes. The fix is production-ready and consistent with existing code patterns.

---

**Fixed By**: GitHub Copilot Agent  
**Date**: 19 October 2025  
**Testing**: Verified in development environment
