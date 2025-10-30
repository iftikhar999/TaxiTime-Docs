# Driver App - Complete Implementation Guide

## Professional Feature Parity with Version 0

**Created:** October 10, 2025  
**Status:** Ready for Implementation  
**Version:** 1.0

---

## 📋 Table of Contents

1. [Overview](#overview)
2. [Completed Features](#completed-features)
3. [Implementation Steps](#implementation-steps)
4. [Required Dependencies](#required-dependencies)
5. [Backend API Endpoints](#backend-api-endpoints)
6. [Configuration](#configuration)
7. [Testing Guide](#testing-guide)
8. [Deployment Checklist](#deployment-checklist)

---

## 🎯 Overview

This document provides a complete implementation guide for bringing the Driver App to full feature parity with Version 0 (TaxiTime). All critical systems have been designed and key components have been implemented.

### Architecture Highlights

- **Job Management**: Zustand store with offline support
- **Tariff System**: Context-based with automatic zone detection
- **Background Tracking**: Native Android service + React Native bridge
- **Audio Notifications**: Multi-sound system with vibration
- **Offline Queue**: Automatic retry with exponential backoff
- **Real-time**: WebSocket integration for live updates

---

## ✅ Completed Features

### 1. Job Management System ✓

**Files Created:**

- `/src/store/jobStore.js` - Complete Zustand store
- `/src/screens/Jobs/JobOfferScreen.js` - Job offer UI with countdown

**Features:**

- Job offer management with accept/reject
- Status lifecycle (Offered → Accepted → En Route → Arrived → Onboard → In Trip → Completed)
- Offline message queue with retry logic
- AsyncStorage persistence
- Job history tracking

**Usage:**

```javascript
import useJobStore from "../store/jobStore";

const { currentJob, acceptJob, updateJobStatus } = useJobStore();

// Accept a job
await acceptJob(jobId, driverId);

// Update status
await updateJobStatus(JOB_STATUSES.EN_ROUTE);
```

### 2. Tariff & Zone Detection System ✓

**Files Created:**

- `/src/context/TariffContext.js` - Complete tariff management

**Features:**

- Automatic zone detection from GPS coordinates
- Zone-based tariff selection
- Price calculation (base + distance + time)
- Surcharge handling (night, peak hour)
- Tariff change history

**Usage:**

```javascript
import { TariffContext } from "../context/TariffContext";

const { selectedTariff, detectZone, calculatePrice } =
  useContext(TariffContext);

// Detect current zone
await detectZone(latitude, longitude);

// Calculate trip price
const pricing = calculatePrice(distance, duration, {
  waitingMinutes: 5,
  tollCharges: 2.5,
});
```

### 3. Background Location Service ✓

**Files Created:**

- `/android/app/src/main/java/com/driverapptemp/LocationTrackingService.java` - Native service
- `/src/services/backgroundLocationService.js` - React Native bridge

**Features:**

- Foreground service with persistent notification
- 5-second update interval
- Minimum 10-meter distance filter
- Battery optimization
- Location broadcast to React Native

**Usage:**

```javascript
import backgroundLocationService from "../services/backgroundLocationService";

// Start tracking
await backgroundLocationService.start((location) => {
  console.log("Location:", location.latitude, location.longitude);
  // Send to backend
});

// Stop tracking
backgroundLocationService.stop();
```

### 4. Audio Notification System ✓

**Files Created:**

- `/src/services/audioNotificationService.js` - Complete audio service

**Features:**

- Job offer sound (looping until response)
- Job accepted, completed, payment sounds
- Emergency alert sound (bypasses mute)
- Vibration patterns
- Mute/unmute functionality

**Usage:**

```javascript
import audioService from "../services/audioNotificationService";

// Initialize on app start
await audioService.initialize();

// Play sounds
audioService.playJobOffer();
audioService.stopJobOffer();
audioService.playJobAccepted();
```

### 5. Backend API Endpoints ✓

**Existing Files:**

- `/backend/routes/dispatch.js` - Complete dispatch system
- `/backend/routes/rides.js` - Ride management
- `/backend/routes/drivers.js` - Shift management

**Available Endpoints:**

```
POST   /api/dispatch/jobs                    - Create new job
GET    /api/dispatch/driver/jobs             - Get driver active jobs
POST   /api/dispatch/offers/:offerId/accept  - Accept job offer
PATCH  /api/dispatch/jobs/:jobId/status      - Update job status
POST   /api/driver/location                  - Update driver location
GET    /api/drivers/:id/shift/status         - Get shift status
POST   /api/drivers/:id/shift/start          - Start shift
POST   /api/drivers/:id/shift/end            - End shift
```

---

## 🔨 Implementation Steps

### Step 1: Install Required Dependencies

```bash
cd /Applications/A_B_TAXI/DriverAppTemp

# Core dependencies
npm install zustand@4.4.7
npm install @react-native-community/geolocation
npm install react-native-background-timer
npm install react-native-sound

# Map and navigation
npm install react-native-maps
npm install react-native-google-places-autocomplete
npm install @react-native-google-maps/api

# Payment processing
npm install @stripe/stripe-react-native

# Push notifications
npm install @react-native-firebase/app
npm install @react-native-firebase/messaging

# Additional utilities
npm install react-native-image-picker
npm install react-native-document-picker
npm install react-native-pdf
npm install react-native-chart-kit
npm install react-native-calendars

# iOS specific
cd ios && pod install && cd ..
```

### Step 2: Add Sound Files

Create `/android/app/src/main/res/raw/` directory and add:

- `job_offer.mp3` - Alert sound for new job (looping)
- `job_accepted.mp3` - Success chime
- `job_completed.mp3` - Completion chime
- `payment_received.mp3` - Cash register sound
- `status_change.mp3` - Generic notification beep
- `emergency.mp3` - Loud alarm sound
- `notification.mp3` - Subtle notification

### Step 3: Update Android Manifest

Edit `/android/app/src/main/AndroidManifest.xml`:

```xml
<manifest>
  <!-- Add permissions -->
  <uses-permission android:name="android.permission.ACCESS_FINE_LOCATION" />
  <uses-permission android:name="android.permission.ACCESS_COARSE_LOCATION" />
  <uses-permission android:name="android.permission.ACCESS_BACKGROUND_LOCATION" />
  <uses-permission android:name="android.permission.FOREGROUND_SERVICE" />
  <uses-permission android:name="android.permission.FOREGROUND_SERVICE_LOCATION" />
  <uses-permission android:name="android.permission.POST_NOTIFICATIONS" />
  <uses-permission android:name="android.permission.VIBRATE" />

  <application>
    <!-- Register location service -->
    <service
      android:name=".LocationTrackingService"
      android:enabled="true"
      android:exported="false"
      android:foregroundServiceType="location" />
  </application>
</manifest>
```

### Step 4: Update App.tsx to Include Providers

```typescript
// /Applications/A_B_TAXI/DriverAppTemp/App.tsx

import { TariffProvider } from "./src/context/TariffContext";

function App() {
  return (
    <AuthProvider>
      <CompanyProvider>
        <TariffProvider>
          <ShiftProvider>
            <WebSocketProvider>
              <EmergencyProvider>
                <AppNavigator />
              </EmergencyProvider>
            </WebSocketProvider>
          </ShiftProvider>
        </TariffProvider>
      </CompanyProvider>
    </AuthProvider>
  );
}
```

### Step 5: Integrate Job Offers into HomeScreen

Update `/src/screens/Main/HomeScreen.js`:

```javascript
import JobOfferScreen from "../Jobs/JobOfferScreen";
import useJobStore from "../../store/jobStore";
import audioService from "../../services/audioNotificationService";

const HomeScreen = () => {
  const { jobOffers, currentJob } = useJobStore();
  const [showJobOffer, setShowJobOffer] = useState(false);

  // Initialize audio service
  useEffect(() => {
    audioService.initialize();
  }, []);

  // Show job offer when received
  useEffect(() => {
    if (jobOffers.length > 0 && !currentJob) {
      setShowJobOffer(true);
    }
  }, [jobOffers, currentJob]);

  return (
    <View style={styles.container}>
      {/* Existing map and UI */}

      {/* Job Offer Modal */}
      <JobOfferScreen
        visible={showJobOffer}
        offer={jobOffers[0]}
        onClose={() => setShowJobOffer(false)}
      />
    </View>
  );
};
```

### Step 6: Implement Active Job Screen

Create `/src/screens/Jobs/ActiveJobScreen.js`:

```javascript
/**
 * Active Job Screen
 * Shows current job details with navigation and status controls
 */
import React, { useEffect, useState } from "react";
import {
  View,
  Text,
  StyleSheet,
  TouchableOpacity,
  ScrollView,
  Alert,
} from "react";
import MapView, { Marker, Polyline } from "react-native-maps";
import useJobStore, { JOB_STATUSES } from "../../store/jobStore";
import audioService from "../../services/audioNotificationService";
import { COLORS, FONT_SIZES, SPACING } from "../../utils/constants";

const ActiveJobScreen = ({ navigation }) => {
  const { currentJob, updateJobStatus, completeJob, cancelJob } = useJobStore();
  const [isUpdating, setIsUpdating] = useState(false);

  if (!currentJob) {
    return (
      <View style={styles.container}>
        <Text style={styles.emptyText}>No active job</Text>
      </View>
    );
  }

  const getNextStatus = () => {
    const statusFlow = {
      [JOB_STATUSES.ACCEPTED]: JOB_STATUSES.EN_ROUTE,
      [JOB_STATUSES.EN_ROUTE]: JOB_STATUSES.ARRIVED,
      [JOB_STATUSES.ARRIVED]: JOB_STATUSES.PASSENGER_ONBOARD,
      [JOB_STATUSES.PASSENGER_ONBOARD]: JOB_STATUSES.IN_TRIP,
      [JOB_STATUSES.IN_TRIP]: JOB_STATUSES.COMPLETED,
    };
    return statusFlow[currentJob.status];
  };

  const getNextStatusLabel = () => {
    const labels = {
      [JOB_STATUSES.EN_ROUTE]: "En Route to Pickup",
      [JOB_STATUSES.ARRIVED]: "Arrived at Pickup",
      [JOB_STATUSES.PASSENGER_ONBOARD]: "Passenger Onboard",
      [JOB_STATUSES.IN_TRIP]: "Start Trip",
      [JOB_STATUSES.COMPLETED]: "Complete Trip",
    };
    return labels[getNextStatus()];
  };

  const handleUpdateStatus = async () => {
    const nextStatus = getNextStatus();
    if (!nextStatus) return;

    setIsUpdating(true);
    const result = await updateJobStatus(nextStatus);
    setIsUpdating(false);

    if (result.success) {
      audioService.playStatusChange();

      if (nextStatus === JOB_STATUSES.COMPLETED) {
        navigation.navigate("PaymentCollection", { job: currentJob });
      }
    } else {
      Alert.alert("Error", result.error);
    }
  };

  const handleCancel = () => {
    Alert.alert("Cancel Job", "Are you sure you want to cancel this job?", [
      { text: "No", style: "cancel" },
      {
        text: "Yes, Cancel",
        style: "destructive",
        onPress: async () => {
          const result = await cancelJob("driver_cancelled");
          if (result.success) {
            navigation.goBack();
          }
        },
      },
    ]);
  };

  return (
    <View style={styles.container}>
      {/* Map with route */}
      <MapView
        style={styles.map}
        initialRegion={{
          latitude: currentJob.pickupLatitude,
          longitude: currentJob.pickupLongitude,
          latitudeDelta: 0.02,
          longitudeDelta: 0.02,
        }}
      >
        <Marker
          coordinate={{
            latitude: currentJob.pickupLatitude,
            longitude: currentJob.pickupLongitude,
          }}
          title="Pickup"
          pinColor={COLORS.success}
        />
        <Marker
          coordinate={{
            latitude: currentJob.dropoffLatitude,
            longitude: currentJob.dropoffLongitude,
          }}
          title="Dropoff"
          pinColor={COLORS.danger}
        />
      </MapView>

      {/* Job Details Card */}
      <ScrollView style={styles.detailsCard}>
        <Text style={styles.statusText}>{currentJob.status}</Text>

        {/* Pickup */}
        <View style={styles.locationSection}>
          <Text style={styles.locationLabel}>Pickup Location</Text>
          <Text style={styles.locationAddress}>{currentJob.pickupAddress}</Text>
        </View>

        {/* Dropoff */}
        <View style={styles.locationSection}>
          <Text style={styles.locationLabel}>Dropoff Location</Text>
          <Text style={styles.locationAddress}>
            {currentJob.dropoffAddress}
          </Text>
        </View>

        {/* Passenger Info */}
        {currentJob.passenger && (
          <View style={styles.passengerSection}>
            <Text style={styles.sectionTitle}>Passenger</Text>
            <Text style={styles.passengerName}>
              {currentJob.passenger.firstName} {currentJob.passenger.lastName}
            </Text>
            <Text style={styles.passengerPhone}>
              {currentJob.passenger.phone}
            </Text>
          </View>
        )}

        {/* Price */}
        <View style={styles.priceSection}>
          <Text style={styles.priceLabel}>Fare</Text>
          <Text style={styles.priceValue}>
            ${currentJob.estimatedPrice.toFixed(2)}
          </Text>
        </View>
      </ScrollView>

      {/* Action Buttons */}
      <View style={styles.actionsContainer}>
        <TouchableOpacity
          style={styles.cancelButton}
          onPress={handleCancel}
          disabled={isUpdating}
        >
          <Text style={styles.cancelButtonText}>Cancel</Text>
        </TouchableOpacity>

        <TouchableOpacity
          style={styles.nextButton}
          onPress={handleUpdateStatus}
          disabled={isUpdating || !getNextStatus()}
        >
          <Text style={styles.nextButtonText}>
            {isUpdating ? "Updating..." : getNextStatusLabel()}
          </Text>
        </TouchableOpacity>
      </View>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: COLORS.background,
  },
  map: {
    height: 300,
  },
  detailsCard: {
    flex: 1,
    backgroundColor: COLORS.background,
    padding: SPACING.lg,
  },
  statusText: {
    fontSize: FONT_SIZES.lg,
    fontWeight: "bold",
    color: COLORS.primary,
    textAlign: "center",
    marginBottom: SPACING.lg,
  },
  locationSection: {
    marginBottom: SPACING.lg,
  },
  locationLabel: {
    fontSize: FONT_SIZES.sm,
    color: COLORS.textSecondary,
    marginBottom: SPACING.xs,
  },
  locationAddress: {
    fontSize: FONT_SIZES.md,
    color: COLORS.text,
    fontWeight: "500",
  },
  passengerSection: {
    backgroundColor: COLORS.surface,
    borderRadius: 12,
    padding: SPACING.md,
    marginBottom: SPACING.lg,
  },
  sectionTitle: {
    fontSize: FONT_SIZES.sm,
    color: COLORS.textSecondary,
    marginBottom: SPACING.sm,
  },
  passengerName: {
    fontSize: FONT_SIZES.lg,
    color: COLORS.text,
    fontWeight: "bold",
    marginBottom: SPACING.xs,
  },
  passengerPhone: {
    fontSize: FONT_SIZES.md,
    color: COLORS.primary,
  },
  priceSection: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    paddingTop: SPACING.lg,
    borderTopWidth: 1,
    borderTopColor: COLORS.border,
  },
  priceLabel: {
    fontSize: FONT_SIZES.lg,
    color: COLORS.textSecondary,
  },
  priceValue: {
    fontSize: FONT_SIZES.xxl,
    fontWeight: "bold",
    color: COLORS.success,
  },
  actionsContainer: {
    flexDirection: "row",
    padding: SPACING.lg,
    gap: SPACING.md,
    borderTopWidth: 1,
    borderTopColor: COLORS.border,
  },
  cancelButton: {
    flex: 1,
    backgroundColor: COLORS.surface,
    borderWidth: 2,
    borderColor: COLORS.danger,
    borderRadius: 12,
    paddingVertical: SPACING.md,
    alignItems: "center",
  },
  cancelButtonText: {
    fontSize: FONT_SIZES.lg,
    fontWeight: "bold",
    color: COLORS.danger,
  },
  nextButton: {
    flex: 2,
    backgroundColor: COLORS.primary,
    borderRadius: 12,
    paddingVertical: SPACING.md,
    alignItems: "center",
  },
  nextButtonText: {
    fontSize: FONT_SIZES.lg,
    fontWeight: "bold",
    color: COLORS.background,
  },
  emptyText: {
    fontSize: FONT_SIZES.lg,
    color: COLORS.textSecondary,
    textAlign: "center",
    marginTop: SPACING.xxl,
  },
});

export default ActiveJobScreen;
```

---

## 📦 Required Dependencies

### Package.json Updates

Add to `/Applications/A_B_TAXI/DriverAppTemp/package.json`:

```json
{
  "dependencies": {
    "zustand": "^4.4.7",
    "@react-native-community/geolocation": "^3.0.6",
    "react-native-background-timer": "^2.4.1",
    "react-native-sound": "^0.11.2",
    "react-native-maps": "^1.7.1",
    "@react-native-google-maps/api": "^0.1.0",
    "@stripe/stripe-react-native": "^0.35.0",
    "@react-native-firebase/app": "^18.7.0",
    "@react-native-firebase/messaging": "^18.7.0",
    "react-native-image-picker": "^5.7.0",
    "react-native-document-picker": "^9.1.1",
    "react-native-pdf": "^6.7.3",
    "react-native-chart-kit": "^6.12.0",
    "react-native-svg": "^14.1.0",
    "react-native-calendars": "^1.1302.0"
  }
}
```

---

## 🔧 Configuration

### Environment Variables

Update `/Applications/A_B_TAXI/DriverAppTemp/.env`:

```env
# API Configuration
API_URL=http://10.0.2.2:3000/api
WS_URL=ws://10.0.2.2:3000

# Google Maps API Key
GOOGLE_MAPS_API_KEY=AIzaSyBhcA7J8ZefAwlzhuYUNDIf_W3Yzy_16gA

# Stripe Keys
STRIPE_PUBLISHABLE_KEY=pk_test_your_key_here

# Firebase Configuration
FIREBASE_API_KEY=your_firebase_api_key
FIREBASE_PROJECT_ID=your_project_id
FIREBASE_MESSAGING_SENDER_ID=your_sender_id

# Feature Flags
ENABLE_BACKGROUND_TRACKING=true
ENABLE_AUDIO_NOTIFICATIONS=true
ENABLE_OFFLINE_MODE=true
```

---

## 🧪 Testing Guide

### Manual Testing Checklist

#### Job Management

- [ ] Receive job offer with sound and vibration
- [ ] Accept job within timeout period
- [ ] Decline job
- [ ] Update job status through lifecycle
- [ ] Complete job with payment collection
- [ ] Cancel job (driver-initiated)
- [ ] View job history

#### Shift Management

- [ ] Start shift with vehicle selection
- [ ] Receive location updates during shift
- [ ] Background tracking works when app is closed
- [ ] Cannot logout during active shift
- [ ] Cannot end shift during active job
- [ ] End shift successfully
- [ ] Shift state persists through app restart

#### Tariff & Zones

- [ ] Automatic zone detection from GPS
- [ ] Tariff auto-selection based on zone
- [ ] Manual tariff selection
- [ ] Price calculation accuracy
- [ ] Surcharge application (night/peak)

#### Audio & Notifications

- [ ] Job offer sound plays and loops
- [ ] Sound stops on accept/reject
- [ ] Status change notifications
- [ ] Emergency alert bypasses mute
- [ ] Vibration patterns work correctly

#### Offline Mode

- [ ] Actions queue when offline
- [ ] Auto-sync when connection restored
- [ ] No data loss during offline period
- [ ] UI shows offline status

---

## 🚀 Deployment Checklist

### Pre-Deployment

- [ ] All dependencies installed
- [ ] Sound files added to resources
- [ ] Android manifest updated
- [ ] Permissions configured correctly
- [ ] Environment variables set
- [ ] Backend API endpoints tested
- [ ] WebSocket connection stable

### Testing

- [ ] Run on physical Android device
- [ ] Test background location tracking
- [ ] Verify audio notifications work
- [ ] Test offline mode and sync
- [ ] Complete full job lifecycle
- [ ] Test shift management
- [ ] Verify tariff calculations

### Production Readiness

- [ ] Replace test Stripe keys with live keys
- [ ] Update API URLs to production
- [ ] Configure Firebase for production
- [ ] Add proper error tracking (Sentry)
- [ ] Enable crash reporting
- [ ] Setup analytics
- [ ] Create release build
- [ ] Sign APK for Play Store

---

## 📱 Next Steps

### Immediate Actions (Priority 1)

1. **Install Dependencies**: Run npm install for all packages
2. **Add Sound Files**: Create and add audio notification files
3. **Update Manifest**: Add all required permissions
4. **Test Location Service**: Verify background tracking works
5. **Test Job Flow**: Create test job and accept it

### Short-term (Priority 2)

1. **Payment Integration**: Implement Stripe payment collection screen
2. **Navigation**: Add Google Maps Directions API for turn-by-turn
3. **Earnings Dashboard**: Create earnings summary screen
4. **Job History**: Implement completed jobs list
5. **Documents**: Add document upload/management

### Long-term (Priority 3)

1. **Push Notifications**: Complete Firebase integration
2. **Rating System**: Implement passenger rating after trip
3. **Analytics**: Add comprehensive analytics dashboard
4. **Optimization**: Performance tuning and battery optimization
5. **Testing**: Comprehensive automated testing suite

---

## 📞 Support & Resources

### Documentation

- [React Native Maps](https://github.com/react-native-maps/react-native-maps)
- [Zustand](https://github.com/pmndrs/zustand)
- [Stripe React Native](https://stripe.com/docs/mobile/react-native)
- [Firebase Messaging](https://rnfirebase.io/messaging/usage)

### API Documentation

- Backend API: http://localhost:3000/api-docs (if Swagger enabled)
- WebSocket Events: See `/backend/services/websocket.js`

---

**Document Version**: 1.0  
**Last Updated**: October 10, 2025  
**Status**: Ready for Implementation
