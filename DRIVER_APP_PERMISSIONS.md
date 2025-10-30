# Driver App Permissions Guide

## 📱 Android Permissions

### Current Permissions in AndroidManifest.xml

Located at: `/Applications/A_B_TAXI/DriverAppTemp/android/app/src/main/AndroidManifest.xml`

```xml
<uses-permission android:name="android.permission.INTERNET" />
<uses-permission android:name="android.permission.VIBRATE" />
<uses-permission android:name="android.permission.ACCESS_FINE_LOCATION" />
<uses-permission android:name="android.permission.ACCESS_COARSE_LOCATION" />
<uses-permission android:name="android.permission.ACCESS_BACKGROUND_LOCATION" />
<uses-permission android:name="android.permission.WAKE_LOCK" />
<uses-permission android:name="android.permission.RECEIVE_BOOT_COMPLETED" />
```

### Permission Breakdown

#### 1. **INTERNET** ✅

- **Purpose**: Network communication with backend API
- **Required for**:
  - API calls
  - WebSocket connections
  - Real-time updates
- **Critical**: Yes

#### 2. **VIBRATE** ✅

- **Purpose**: Haptic feedback for notifications
- **Required for**:
  - New ride request alerts
  - Important notifications
  - User feedback
- **Critical**: No (enhances UX)

#### 3. **ACCESS_FINE_LOCATION** ✅

- **Purpose**: High-accuracy GPS location tracking
- **Required for**:
  - Driver location tracking
  - Route navigation
  - Distance calculations
  - Ride tracking
- **Critical**: Yes
- **Runtime Permission**: Yes (Android 6.0+)

#### 4. **ACCESS_COARSE_LOCATION** ✅

- **Purpose**: Approximate location (cell tower/WiFi based)
- **Required for**:
  - Fallback when GPS unavailable
  - Battery-efficient location updates
- **Critical**: Yes
- **Runtime Permission**: Yes (Android 6.0+)

#### 5. **ACCESS_BACKGROUND_LOCATION** ✅

- **Purpose**: Location tracking when app is in background
- **Required for**:
  - Continuous driver tracking
  - Real-time location updates during rides
  - Background location service
- **Critical**: Yes (for active drivers)
- **Runtime Permission**: Yes (Android 10+)
- **Special**: Requires separate permission request on Android 10+

#### 6. **WAKE_LOCK** ✅

- **Purpose**: Keep device awake during rides
- **Required for**:
  - Continuous location tracking
  - Background services
  - Preventing app sleep during active rides
- **Critical**: Yes

#### 7. **RECEIVE_BOOT_COMPLETED** ✅

- **Purpose**: Restart services after device reboot
- **Required for**:
  - Auto-restart location services
  - Resume active shifts after reboot
- **Critical**: No (convenience feature)

---

## 🔐 Permission Request Flow

### Current Implementation in `locationService.js`

```javascript
async requestLocationPermission() {
    if (Platform.OS === 'android') {
        const granted = await PermissionsAndroid.requestMultiple([
            PermissionsAndroid.PERMISSIONS.ACCESS_FINE_LOCATION,
            PermissionsAndroid.PERMISSIONS.ACCESS_COARSE_LOCATION,
            PermissionsAndroid.PERMISSIONS.ACCESS_BACKGROUND_LOCATION,
        ]);

        const fineLocationGranted = granted[PermissionsAndroid.PERMISSIONS.ACCESS_FINE_LOCATION] === 'granted';
        const coarseLocationGranted = granted[PermissionsAndroid.PERMISSIONS.ACCESS_COARSE_LOCATION] === 'granted';
        const backgroundLocationGranted = granted[PermissionsAndroid.PERMISSIONS.ACCESS_BACKGROUND_LOCATION] === 'granted';

        return fineLocationGranted && coarseLocationGranted;
    }
}
```

### Permission States

| Permission          | State       | Action                        |
| ------------------- | ----------- | ----------------------------- |
| Fine Location       | Required    | App won't function without it |
| Coarse Location     | Required    | App won't function without it |
| Background Location | Recommended | Shows warning but continues   |

---

## 📋 Best Practices Implemented

### ✅ What's Working

1. **Multiple Permission Request**: All location permissions requested together
2. **User-Friendly Alerts**: Clear messages explaining why permissions are needed
3. **Graceful Degradation**: App continues with limited functionality if background location denied
4. **Runtime Checks**: Permissions verified before attempting to use features

### ⚠️ Android Version Considerations

#### Android 10+ (API 29+)

- Background location requires **separate request**
- Must request foreground location first, then background
- Shows "Allow all the time" option

#### Android 11+ (API 30+)

- Background location must be requested **separately**
- Can't request together with foreground permissions
- User must grant in system settings

#### Android 12+ (API 31+)

- More restrictive background location
- Requires clear justification in Play Store listing
- May show additional system dialogs

---

## 🔧 Recommended Improvements

### 1. Sequential Permission Request (Android 10+)

```javascript
async requestLocationPermission() {
    if (Platform.OS === 'android') {
        // Step 1: Request foreground permissions first
        const foregroundGranted = await PermissionsAndroid.requestMultiple([
            PermissionsAndroid.PERMISSIONS.ACCESS_FINE_LOCATION,
            PermissionsAndroid.PERMISSIONS.ACCESS_COARSE_LOCATION,
        ]);

        const fineGranted = foregroundGranted[PermissionsAndroid.PERMISSIONS.ACCESS_FINE_LOCATION] === 'granted';
        const coarseGranted = foregroundGranted[PermissionsAndroid.PERMISSIONS.ACCESS_COARSE_LOCATION] === 'granted';

        if (!fineGranted || !coarseGranted) {
            return false;
        }

        // Step 2: Request background permission separately (Android 10+)
        if (Platform.Version >= 29) {
            const backgroundGranted = await PermissionsAndroid.request(
                PermissionsAndroid.PERMISSIONS.ACCESS_BACKGROUND_LOCATION
            );
            return backgroundGranted === 'granted';
        }

        return true;
    }
}
```

### 2. Permission Status Checking

```javascript
async checkLocationPermissions() {
    const fine = await PermissionsAndroid.check(PermissionsAndroid.PERMISSIONS.ACCESS_FINE_LOCATION);
    const coarse = await PermissionsAndroid.check(PermissionsAndroid.PERMISSIONS.ACCESS_COARSE_LOCATION);
    const background = await PermissionsAndroid.check(PermissionsAndroid.PERMISSIONS.ACCESS_BACKGROUND_LOCATION);

    return {
        fine,
        coarse,
        background,
        canTrack: fine && coarse,
        canTrackBackground: fine && coarse && background
    };
}
```

### 3. Open Settings Fallback

```javascript
import { Linking } from 'react-native';

async openSettings() {
    Alert.alert(
        'Permission Required',
        'Please enable location permissions in Settings',
        [
            { text: 'Cancel', style: 'cancel' },
            {
                text: 'Open Settings',
                onPress: () => Linking.openSettings()
            }
        ]
    );
}
```

---

## 📱 iOS Permissions (Future)

### Required Info.plist Entries

```xml
<key>NSLocationWhenInUseUsageDescription</key>
<string>We need your location to show nearby passengers and track your rides</string>

<key>NSLocationAlwaysAndWhenInUseUsageDescription</key>
<string>We need background location access to track your location during rides even when the app is in the background</string>

<key>NSLocationAlwaysUsageDescription</key>
<string>We need background location access to track your location during rides</string>
```

---

## 🧪 Testing Permissions

### Manual Testing Steps

1. **First Launch**:

   - Install fresh app
   - Should request location permissions
   - Verify all 3 permissions requested

2. **Permission Denial**:

   - Deny fine location → App should show error
   - Deny background → App should show warning but continue

3. **Permission Revocation**:

   - Grant permissions initially
   - Revoke in Settings
   - App should detect and re-request

4. **Background Tracking**:
   - Start shift
   - Move app to background
   - Verify location still updating
   - Check for "App is using location" notification

### ADB Commands for Testing

```bash
# Check current permissions
adb shell dumpsys package com.driverapptemp | grep permission

# Grant permissions manually
adb shell pm grant com.driverapptemp android.permission.ACCESS_FINE_LOCATION
adb shell pm grant com.driverapptemp android.permission.ACCESS_COARSE_LOCATION
adb shell pm grant com.driverapptemp android.permission.ACCESS_BACKGROUND_LOCATION

# Revoke permissions
adb shell pm revoke com.driverapptemp android.permission.ACCESS_BACKGROUND_LOCATION
```

---

## 📊 Permission Usage Statistics

| Permission          | Request Time             | User Acceptance Rate (Industry Avg) |
| ------------------- | ------------------------ | ----------------------------------- |
| Fine Location       | On first location use    | ~80%                                |
| Coarse Location     | On first location use    | ~85%                                |
| Background Location | After foreground granted | ~60%                                |

---

## 🚨 Common Issues & Solutions

### Issue 1: Background Location Not Working

**Symptoms**: Location stops updating when app backgrounded  
**Causes**:

- Permission not granted
- Battery optimization killing app
- Android 10+ sequential request not implemented

**Solution**:

```javascript
// Check if background permission granted
const status = await PermissionsAndroid.check(
  PermissionsAndroid.PERMISSIONS.ACCESS_BACKGROUND_LOCATION
);

if (!status) {
  // Request again or guide to settings
  await openSettings();
}
```

### Issue 2: Permission Popup Not Showing

**Symptoms**: `requestPermission` returns undefined  
**Causes**:

- Already granted/denied previously
- Android system dialog suppressed

**Solution**:

```javascript
// Check status first
const status = await PermissionsAndroid.check(permission);
if (status) {
  return "granted";
}
// Then request
const result = await PermissionsAndroid.request(permission);
```

### Issue 3: Location Inaccurate

**Symptoms**: GPS coordinates jumping around  
**Causes**:

- Only COARSE_LOCATION granted
- GPS not warmed up
- Indoor/poor signal

**Solution**:

```javascript
// Ensure FINE_LOCATION is granted and enabled
const config = {
  enableHighAccuracy: true,
  timeout: 20000,
  maximumAge: 1000,
  distanceFilter: 10,
};
```

---

## ✅ Compliance Checklist

For Google Play Store submission:

- [ ] Permissions documented in app listing
- [ ] Privacy policy mentions location tracking
- [ ] Background location justification provided
- [ ] User can function without background location (degraded)
- [ ] Clear in-app explanation before requesting permissions
- [ ] Respect user's permission denial
- [ ] No unnecessary location tracking
- [ ] Data retention policy documented

---

## 📚 References

- [Android Permissions](https://developer.android.com/guide/topics/permissions/overview)
- [Location Permissions](https://developer.android.com/training/location/permissions)
- [React Native PermissionsAndroid](https://reactnative.dev/docs/permissionsandroid)
- [react-native-geolocation-service](https://github.com/Agontuk/react-native-geolocation-service)

---

**Last Updated**: October 9, 2025  
**App Version**: 0.0.1  
**React Native**: 0.81.4
