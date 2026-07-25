# Full-Screen Job Notification Implementation

## Overview

Implemented full-screen notification system for job assignments that works **even when the device is locked**, similar to incoming call notifications.

## Date: January 18, 2026

## What Was Implemented

### 1. Native Android Module: `JobNotificationModule.java`

**Location:** `/android/app/src/main/java/com/taxitime/driverv1/JobNotificationModule.java`

**Features:**

- ✅ Full-screen notification that appears even on locked devices
- ✅ Vibration pattern (500ms on, 200ms off, repeated)
- ✅ Sound notification with device default tone
- ✅ LED lights (green, 500ms interval)
- ✅ Action buttons: "Accept" and "Reject"
- ✅ BigTextStyle for rich notification content
- ✅ High priority notification (PRIORITY_MAX)
- ✅ Category: CALL (treated like phone call)

**Methods:**

```java
showJobNotification(jobId, pickupAddress, dropoffAddress, fare, promise)
cancelJobNotification(promise)
areNotificationsEnabled(promise)
```

### 2. Permissions Added

**Location:** `android/app/src/main/AndroidManifest.xml`

```xml
<uses-permission android:name="android.permission.USE_FULL_SCREEN_INTENT" />
<uses-permission android:name="android.permission.VIBRATE" />
<uses-permission android:name="android.permission.POST_NOTIFICATIONS" />
```

### 3. Integration with Socket.IO

**Location:** `src/services/driverSocket.ts`

**Flow when job is assigned:**

1. Socket receives `job_assigned` event
2. Shows full-screen notification (works on locked screen)
3. Brings app to foreground (if unlocked)
4. Notifies React Native callbacks

**Code:**

```typescript
socket.on("job_assigned", async (jobData: any) => {
  // Show notification even if device is locked
  const { JobNotification } = NativeModules;
  await JobNotification.showJobNotification(
    jobData.id,
    jobData.pickupAddress,
    jobData.dropoffAddress,
    `$${jobData.estimatedPrice.toFixed(2)}`,
  );

  // Bring app to foreground if unlocked
  const { AppBringToFront } = NativeModules;
  await AppBringToFront.bringToFront();

  // Notify callbacks
  jobAssignedCallbacks.forEach((callback) => callback(jobData));
});

// Cancel notification when job is cancelled
socket.on("job:cancelled", (data) => {
  JobNotification.cancelJobNotification();
});
```

### 4. Backend Retry Mechanism

**Location:** `backend/services/jobService.js`

**Features:**

- ✅ Automatic retry: Sends job 3 times (configurable)
- ✅ 2-second delay between retries
- ✅ Stops retrying if driver accepts
- ✅ Emits events to dispatcher when retries exhausted

**Configuration:**

```javascript
const MAX_RETRY_ATTEMPTS = 3;
const RETRY_DELAY_MS = 2000;
```

## How It Works

### Locked Device Scenario:

1. **Job Assigned** → Backend sends via Socket.IO
2. **Notification Shows** → Full-screen notification appears even if:
   - Device is locked
   - App is in background
   - App is killed (if Socket.IO is running via foreground service)
3. **Driver Unlocks** → Sees notification immediately
4. **Tap Notification** → Opens app directly to job screen
5. **Action Buttons** → Can accept/reject from notification

### Unlocked Device Scenario:

1. **Job Assigned** → Socket.IO receives event
2. **Notification Shows** → Appears in notification bar
3. **App Opens** → Automatically brought to foreground
4. **Vibrates & Sounds** → Alerts driver
5. **Job Displayed** → Driver sees job details immediately

## Testing Instructions

### Test 1: Locked Device

1. Lock your device (press power button)
2. Dispatcher sends job to your driver ID
3. **Expected Result:**
   - Phone vibrates (500ms, 200ms, 500ms pattern)
   - Sound plays (default notification tone)
   - Full-screen notification appears on lock screen
   - Shows: "🚕 New Job Assignment!"
   - Displays: Pickup address, dropoff address, fare
   - Has "Accept" and "Reject" buttons

### Test 2: Background App

1. Open driver app, go to Available status
2. Press Home button (app goes to background)
3. Dispatcher sends job
4. **Expected Result:**
   - Notification appears in notification tray
   - App automatically comes to foreground
   - Job details shown in app
   - Vibration + sound alert

### Test 3: Retry Mechanism

1. Send job to driver
2. Driver doesn't accept within 30 seconds
3. **Expected Result:**
   - Job automatically re-sent (Attempt 2/3)
   - Wait 2 seconds
   - Job re-sent again (Attempt 3/3)
   - After 3 attempts, dispatcher notified

### Test 4: Job Cancellation

1. Job sent to driver (notification shown)
2. Dispatcher cancels job before driver accepts
3. **Expected Result:**
   - Notification automatically removed
   - Socket emits `job:cancelled` event
   - Driver sees cancellation message (if app open)

## Backend Logs to Watch

```bash
# Job Assignment
🚨 JobService: Emitting job_assigned to driver_<ID> for job <JOB_ID>
📡 Driver namespace connected sockets: 2
📡 Sockets in room driver_<ID>: 1
✅ Job assignment notification sent to driver <ID>

# Retry Mechanism
🔄 Retry mechanism initialized for job <ID> - Attempt 1/3
🔄 Job <ID> not accepted - Retry attempt 2/3
📱 Retry 2: Job <ID> re-sent to driver <ID>
⏰ Job <ID> max retries (3) exhausted - driver <ID> did not accept
```

## Android Logs to Watch

```bash
adb logcat | grep -E "(JobNotification|job_assigned|📱)"

# Expected output:
🔔 Full-screen notification shown (works even on locked device)
📱 App brought to foreground
```

## Configuration

### Admin Panel: Performance Config

```json
{
  "jobs": {
    "jobOfferTimeout": 30000, // 30 seconds per attempt
    "maxRetryAttempts": 3, // 1-5 attempts
    "retryDelayMs": 2000 // 2 seconds between retries
  }
}
```

## Key Features

✅ **Works on Locked Screen** - Full-screen intent shows notification even when device locked
✅ **Multiple Alerts** - Vibration + Sound + LED + Visual notification
✅ **Action Buttons** - Accept/Reject directly from notification
✅ **Auto Retry** - Backend automatically retries 3 times with 2-second delays
✅ **Auto Foreground** - App automatically opens when job assigned
✅ **Smart Cancellation** - Notification removed if job cancelled
✅ **High Priority** - Treated like phone call (CATEGORY_CALL)

## Technical Details

### Notification Priority

- **Category:** `CATEGORY_CALL` - Highest priority (like phone calls)
- **Priority:** `PRIORITY_MAX` - Always shown
- **Full Screen Intent:** `true` - Shows on locked screen
- **Visibility:** `VISIBILITY_PUBLIC` - Visible on lock screen

### Android 12+ Compatibility

- Uses `PendingIntent.FLAG_IMMUTABLE` for Android 12+
- Notification channels properly configured
- Permissions requested at runtime

### Socket.IO Integration

- Event: `job_assigned` triggers notification
- Event: `job:cancelled` removes notification
- Real-time delivery with retry mechanism

## Files Modified

1. ✅ `JobNotificationModule.java` - Native notification module (NEW)
2. ✅ `JobNotificationPackage.java` - React Native bridge (NEW)
3. ✅ `MainApplication.kt` - Registered new package
4. ✅ `AndroidManifest.xml` - Added permissions
5. ✅ `driverSocket.ts` - Integrated notification calls
6. ✅ `jobService.js` - Added retry mechanism
7. ✅ `performanceConfig.js` - Added retry configuration

## Next Steps

### Optional Enhancements:

1. **Custom Ringtone** - Add taxi-specific notification sound
2. **Notification Sound Loop** - Keep playing until acknowledged
3. **Heads-Up Display** - Show floating notification window
4. **Statistics Tracking** - Track acceptance rate per retry attempt
5. **A/B Testing** - Test different notification styles

## Support

- Android 8.0+ (API 26+) required for notification channels
- Android 10+ (API 29+) for full-screen intent on locked screen
- Works on all Android devices with notification support
