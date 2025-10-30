# Real-Time Driver Updates - Complete Implementation

## Overview

This document describes the complete real-time driver data synchronization system between the driver mobile app and the dispatch portal.

## Components

### 1. Driver Status Updates ✅

**Status:** WORKING

- Driver changes status (AVAILABLE, BUSY, AWAY, OFFLINE) on mobile app
- Backend broadcasts to dispatch portal in real-time
- Dispatch portal updates driver list immediately

**Flow:**

```
Driver Mobile App → driver:status:update → Backend → dispatch_${companyId} room → Dispatch Portal
```

**Files:**

- Mobile: `/mobile/driver-app-v1/src/services/driverService.ts`
- Mobile: `/mobile/driver-app-v1/src/services/driverSocket.ts`
- Backend: `/backend/socket-handlers/enhancedDriverStatusHandlers.js`
- Frontend: `/frontend/dispatch/src/hooks/useDispatchController.ts`

### 2. Driver Location Updates ✅

**Status:** WORKING

- Driver's GPS location is tracked continuously (every 2 seconds, throttled)
- Location updates sent via Socket.IO to backend
- Backend broadcasts location to dispatch portal
- Dispatch portal shows driver icon on map in real-time

**Flow:**

```
Native GPS → LocationService → LocationContext → driverSocket.emitDriverLocation()
    ↓
driver:location:update → Backend (enhancedDriverStatusHandlers)
    ↓
Broadcast to: dispatch_${companyId}, company_${companyId}, super_admin, all_dispatchers
    ↓
Dispatch Portal receives → Updates driver.position → Map shows updated marker
```

**Key Features:**

- **Throttling:** Max 1 update every 2 seconds to prevent flooding
- **Accuracy:** Includes GPS accuracy, speed, heading
- **Real-time Map:** Driver marker moves on dispatch map as driver moves
- **Trail Tracking:** Last 60 location points stored for job tracking

**Files:**

- Mobile: `/mobile/driver-app-v1/src/native/locationService.ts` (Native GPS)
- Mobile: `/mobile/driver-app-v1/src/context/LocationContext.tsx` (React context)
- Mobile: `/mobile/driver-app-v1/src/services/driverSocket.ts` (Socket emission)
- Backend: `/backend/socket-handlers/enhancedDriverStatusHandlers.js` (Handler)
- Frontend: `/frontend/dispatch/src/hooks/useDispatchController.ts` (Receiver)
- Frontend: `/frontend/dispatch/src/components/map/DispatchMap.tsx` (Map display)

### 3. Driver Zone Updates ✅

**Status:** WORKING

- Backend automatically detects driver's zone based on GPS coordinates
- When driver moves into/out of a zone, zone change is broadcast
- Dispatch portal's Zone Management section shows updated zone membership
- Queue position is automatically calculated and updated

**Flow:**

```
Driver Location Update → Backend Zone Detection → driver:zone:changed
    ↓
Broadcast to dispatch portal → Zone Management updates → Queue position shown
```

**Key Features:**

- **Automatic Detection:** Backend uses PostGIS/polygon matching to detect zones
- **Queue Management:** Driver's position in zone queue auto-calculated
- **Zone Display:** Dispatch shows which drivers are in which zones
- **Real-time Updates:** No manual zone selection needed

**Files:**

- Backend: `/backend/socket-handlers/enhancedDriverStatusHandlers.js`
- Backend: `/backend/services/queueManagementService.js` (Zone detection)
- Frontend: `/frontend/dispatch/src/hooks/useDispatchController.ts`

## Socket Events

### Driver → Backend

| Event Name               | Payload                                            | Purpose                                      |
| ------------------------ | -------------------------------------------------- | -------------------------------------------- |
| `authenticate`           | `{userId, companyId}`                              | Register driver socket with backend handlers |
| `driver:status:update`   | `{driverId, status, location, timestamp}`          | Update driver status                         |
| `driver:location:update` | `{driverId, location: {lat, lng, heading, speed}}` | Send GPS location                            |

### Backend → Dispatch

| Event Name               | Payload                                             | Purpose                |
| ------------------------ | --------------------------------------------------- | ---------------------- |
| `driver:status:update`   | `{driverId, status, location, zone, queuePosition}` | Notify status change   |
| `driver:location:update` | `{driverId, location, zone, queuePosition}`         | Notify location change |
| `driver:zone:changed`    | `{driverId, zoneId, zoneName, queuePosition}`       | Notify zone change     |

## Socket Rooms

- `dispatch_${companyId}` - Company-specific dispatchers
- `company_${companyId}` - Company-wide notifications
- `super_admin` - Super admin monitoring
- `all_dispatchers` - Fallback for dispatchers without companyId

## Data Flow Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Driver Mobile App                         │
│  ┌──────────────┐  ┌─────────────┐  ┌──────────────┐       │
│  │ Native GPS   │→ │ Location    │→ │ DriverSocket │       │
│  │ (Android/iOS)│  │ Context     │  │ Service      │       │
│  └──────────────┘  └─────────────┘  └──────────────┘       │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ↓ Socket.IO WebSocket
┌─────────────────────────────────────────────────────────────┐
│                    Backend Server (Node.js)                  │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ enhancedDriverStatusHandlers.js                      │   │
│  │  • Receives driver:location:update                   │   │
│  │  • Stores in PostgreSQL (locationUpdate table)       │   │
│  │  • Detects zone via QueueManagementService           │   │
│  │  • Updates User.preferences.dispatch.lastKnownLocation│   │
│  │  • Broadcasts to dispatch rooms                      │   │
│  └──────────────────────────────────────────────────────┘   │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ↓ Socket.IO Broadcast
┌─────────────────────────────────────────────────────────────┐
│                    Dispatch Portal (React)                   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ useDispatchController.ts                             │   │
│  │  • Listens to driver:location:update                 │   │
│  │  • Calls updateDriverLocation(driverId, position)    │   │
│  │  • Updates Zustand store                             │   │
│  └──────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ DispatchMap.tsx                                      │   │
│  │  • Reads drivers from store                          │   │
│  │  • Filters driversWithLocation (valid coordinates)   │   │
│  │  • Renders markers on Google Maps / Leaflet          │   │
│  │  • Shows driver icon with status color               │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

## Implementation Details

### Mobile App Location Tracking

1. **Native Module** (`LocationServiceModule`)

   - Runs as Android foreground service
   - Uses GPS/Network location providers
   - Emits `DriverLocationUpdate` events

2. **LocationContext**

   - Subscribes to native location events
   - Auto-starts tracking when driver has active shift
   - Calls `emitDriverLocation()` on each update

3. **DriverSocket**
   - Maintains WebSocket connection to `/driver` namespace
   - Authenticates with `userId` and `companyId`
   - Throttles location updates (max 1 per 2 seconds)
   - Emits `driver:location:update` event

### Backend Processing

1. **Socket Handler**

   - Validates latitude/longitude are finite numbers
   - Persists location to `locationUpdate` table
   - Calls `QueueManagementService.updateDriverZoneMembership()`
   - Builds location payload with zone data
   - Broadcasts to dispatch rooms

2. **Zone Detection**

   - Uses PostGIS geometry functions
   - Checks if coordinates are within zone polygons
   - Returns zone ID, name, and queue position
   - Updates driver's `User.preferences.dispatch.currentZone`

3. **Broadcasting**
   - Emits to multiple rooms for redundancy
   - Includes full payload: `{driverId, companyId, location, zone, queuePosition}`
   - Console logs for monitoring: `[BROADCAST LOCATION]`

### Dispatch Portal Reception

1. **Socket Listener**

   - `handleDriverLocationUpdate(payload)`
   - Validates `payload.driverId` and `payload.location`
   - Extracts nested coordinates: `payload.location.latitude`

2. **Store Update**

   - Calls `updateDriverLocation(driverId, position)`
   - Updates driver's `position` field in Zustand store
   - Triggers React re-render

3. **Map Rendering**
   - Filters `driversWithLocation` (valid coordinates)
   - Creates vehicle markers with status colors
   - Uses `driver.position.latitude/longitude` for marker placement
   - Updates marker position on every location update

## Testing

### Location Tracking Test

File: `/backend/test-location-tracking.js`

```bash
cd /Applications/A_B_TAXI/backend
node test-location-tracking.js
```

**What it does:**

- Connects as Driver1 (City Cabs)
- Sets status to AVAILABLE
- Moves through 12 Qatar locations:
  1. The Pearl Qatar
  2. Katara Cultural Village
  3. Souq Waqif
  4. Museum of Islamic Art
  5. Aspire Park
  6. Villaggio Mall
  7. City Center Doha
  8. Hamad International Airport
  9. Education City
  10. West Bay
  11. Lusail City
  12. Al Wakrah
- Updates every 3 seconds
- Includes realistic speed/heading data

**Expected Results:**

- ✅ Backend console shows: `[BROADCAST LOCATION] Driver: cmgt7lmqs000ymxarz2f1edxx, Lat: 25.3712, Lng: 51.5392`
- ✅ Dispatch portal shows driver marker moving on map
- ✅ Browser console shows: `[Dispatch] Received driver:location:update`
- ✅ Zone changes detected automatically

## Troubleshooting

### "No Signal" on Dispatch Map

**Cause:** Driver doesn't have valid GPS coordinates in `driver.position`
**Fix:**

1. Check mobile app has location permissions
2. Verify `emitDriverLocation()` is being called
3. Check backend receives `driver:location:update` event
4. Verify dispatch listens to correct event name
5. Check `updateDriverLocation()` is called in frontend

### Driver Marker Not Moving

**Cause:** Socket event mismatch or data structure issue
**Fix:**

1. Backend emits `driver:location:update` ✅
2. Frontend listens to `driver:location:update` ✅
3. Payload has nested `location` object ✅
4. Frontend accesses `payload.location.latitude` ✅

### Location Not Updating in Real-Time

**Cause:** Socket not connected or not authenticated
**Fix:**

1. Check mobile app calls `ensureDriverSocket()`
2. Verify `authenticate` event is emitted on connect
3. Check backend registers handlers for authenticated socket
4. Verify dispatch portal joined correct socket rooms

## Console Logs for Monitoring

### Backend (Nodemon Terminal)

```
[BROADCAST STATUS] Driver: cmgt7lmqs000ymxarz2f1edxx, Status: AVAILABLE
[BROADCAST LOCATION] Driver: cmgt7lmqs000ymxarz2f1edxx, Lat: 25.3712, Lng: 51.5392
[Socket Broadcast] Event: driver:location:update, Rooms: dispatch_cmgt7lmip0005mxarxkkjup1p, company_cmgt7lmip0005mxarxkkjup1p, super_admin, all_dispatchers
```

### Dispatch Portal (Browser Console)

```
[Dispatch] Received driver:location:update {driverId: "cmgt7lmqs000ymxarz2f1edxx", location: {latitude: 25.3712, longitude: 51.5392, heading: 78, speed: 38}}
[Dispatch] Mapped driver for store: {id: "cmgt7lmqs000ymxarz2f1edxx", name: "Driver1", position: {latitude: 25.3712, longitude: 51.5392, heading: 78}}
```

### Mobile App (React Native Logs)

```
📍 Location updated: 25.3712, 51.5392
🔌 Driver socket connected
✅ Driver authenticated with backend
```

## Performance Considerations

1. **Location Throttling:** 2-second minimum between updates prevents socket flooding
2. **Broadcast Optimization:** Only active drivers in zones are tracked
3. **Map Re-rendering:** React memo prevents unnecessary map re-renders
4. **Trail Storage:** Limited to last 60 points per driver
5. **Zone Detection:** Cached zone geometries for fast polygon matching

## Security

1. **Authentication:** All sockets require valid JWT token
2. **Authorization:** Drivers can only update their own data
3. **Room Isolation:** Company-specific rooms prevent data leakage
4. **Input Validation:** Coordinates validated as finite numbers
5. **Rate Limiting:** Throttling prevents abuse

## Future Enhancements

- [ ] Add location accuracy visualization on map
- [ ] Show driver trail (breadcrumb path) on map
- [ ] Add geofencing alerts for zone boundaries
- [ ] Implement location history playback
- [ ] Add battery-optimized location tracking modes
- [ ] Support offline location queuing

## Summary

✅ **Status Updates:** Real-time, working
✅ **Location Updates:** Real-time, working, shows on map
✅ **Zone Updates:** Automatic detection, real-time, working
✅ **Queue Management:** Position calculated automatically
✅ **Map Visualization:** Driver markers update in real-time
✅ **Zone Display:** Zone management section shows current zones

All three components (status, location, zone) are now fully integrated and working end-to-end!
