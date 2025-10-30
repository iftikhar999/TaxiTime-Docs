# Owner Panel CRUD Issues - Drivers, Zones, and Tariffs

## Date: 8 October 2025

## Overview

Comprehensive analysis and fixes for CRUD operations in the Owner Panel for:

1. **Drivers** - Create, Read, Update, Delete issues
2. **Zones** - Map drawing and CRUD issues
3. **Tariffs** - CRUD issues

---

## 🚨 DRIVERS CRUD ISSUES

### Issue #1: Field Name Mismatch (Create/Update)

**Problem:**

- Frontend sends `name` field
- Backend expects `firstName` and `lastName` separately

**Frontend Form (`Drivers.js`):**

```javascript
driverForm: {
    name: '',  // ❌ Backend doesn't accept this
    email: '',
    phone: '',
    // ...
}
```

**Backend Expects (`owner-drivers.js`):**

```javascript
const { firstName, lastName, email, phone, ... } = req.body;
if (!firstName || !lastName || !email || !phone || !licenseNumber || !licenseExpiry) {
    return res.status(400).json({ message: 'Required fields missing' });
}
```

**Fix Required:**

- Split `name` field into `firstName` and `lastName` on frontend
- OR parse `name` and split it before sending to backend

### Issue #2: Password Field Missing on Create

**Problem:**

- Backend creates user with default password `'Welcome@123'`
- Frontend doesn't provide password field
- Users don't know their initial password

**Current Backend:**

```javascript
const hashedPassword = await bcrypt.hash(password || "Welcome@123", 10);
```

**Fix Required:**

- Add password field to frontend form
- OR auto-generate and display password to admin
- OR send password reset email to driver

### Issue #3: Status Field Value Mismatch

**Problem:**

- Frontend uses lowercase: `'active'`, `'pending'`, `'inactive'`, `'suspended'`
- Backend expects uppercase: `'ACTIVE'`, `'PENDING'`, `'INACTIVE'`, `'SUSPENDED'`
- Backend converts with `upcase()` function, but response returns lowercase
- Inconsistent casing causes UI issues

**Fix Required:**

- Normalize status values across frontend and backend
- OR ensure backend always returns lowercase in responses

### Issue #4: Delete Operation Doesn't Actually Delete

**Problem:**

- Frontend calls `deleteDriver()` expecting deletion
- Backend only sets status to `'TERMINATED'` and `isActive: false`
- Driver still exists in database
- UI shows "deleted" but driver remains

**Current Backend:**

```javascript
await prisma.$transaction([
  prisma.companyDriver.update({
    where: { id: driver.id },
    data: { status: "TERMINATED" },
  }),
  prisma.user.update({
    where: { id: driver.userId },
    data: { isActive: false },
  }),
]);
res.json({ message: "Driver deactivated successfully" });
```

**Fix Required:**

- Either truly delete the record
- OR update frontend to say "Deactivate" instead of "Delete"
- OR add soft delete flag and filter terminated drivers from list

---

## 🗺️ ZONES CRUD ISSUES

### Issue #1: Map Drawing Not Implemented

**Problem:**

- Frontend has mock map implementation
- No actual Google Maps/Leaflet integration
- Drawing functionality is not working
- `polygonGeojson` cannot be captured

**Current Frontend (`Zones.js`):**

```javascript
const initializeMap = () => {
  // Mock map initialization - in real implementation, use Google Maps API
  if (mapRef.current && !mapInstance) {
    const mockMap = {
      center: { lat: 40.7128, lng: -74.006 },
      // ... mock functions
    };
  }
};
```

**Fix Required:**

- Integrate real map library (Leaflet or Google Maps)
- Implement polygon drawing tool
- Capture GeoJSON from drawn polygons
- Add map dependencies to package.json

### Issue #2: Zone Field Name Mismatches

**Problem:**

- Frontend form may use different field names than backend expects

**Backend Expects:**

```javascript
{
  zoneName, // required
    zoneType, // optional, default: 'SERVICE_AREA'
    polygonGeojson, // required, JSON object
    priceMultiplier, // optional, default: 1
    pickupAllowed, // optional, default: true
    dropoffAllowed, // optional, default: true
    notes; // optional
}
```

**Fix Required:**

- Verify frontend form sends correct field names
- Add proper validation on frontend

### Issue #3: Missing Zone Types

**Problem:**

- Backend accepts `zoneType` but no enumeration defined
- Frontend doesn't know what types are valid

**Fix Required:**

- Define zone types enum in backend schema
- Expose zone types in API
- Add dropdown in frontend with valid zone types

---

## 💰 TARIFFS CRUD ISSUES

### Issue #1: Field Name Mismatches

**Problem:**

- Frontend form field names don't match backend expectations

**Backend Expects:**

```javascript
{
  serviceMode, // required (e.g., 'TAXI', 'DELIVERY')
    vehicleType, // required (e.g., 'SEDAN', 'SUV')
    zoneId, // optional
    baseFare, // required (number)
    perKmRate, // required (number)
    perMinuteRate, // required (number)
    minimumFare, // required (number)
    waitingFeePerMinute, // optional (number)
    cancellationFee, // optional (number)
    airportFee, // optional (number)
    nightSurchargeMultiplier, // optional (number, default: 1)
    taxRate, // optional (number, default: 0)
    currency, // optional, default: 'USD'
    validFrom, // optional (date)
    validTo; // optional (date)
}
```

**Frontend Form (`Zones.js` line 34-48):**

```javascript
tariffForm: {
    name: '',          // ❌ Backend doesn't have this
    serviceType: 'TAXI', // ❌ Should be 'serviceMode'
    vehicleType: 'SEDAN',
    zoneId: '',
    baseFare: '',
    perKmRate: '',
    perMinuteRate: '',
    minimumFare: '',
    waitingRate: '',      // ❌ Should be 'waitingFeePerMinute'
    cancellationFee: '',
    currency: 'USD'
}
```

**Fix Required:**

- Rename `serviceType` to `serviceMode`
- Rename `waitingRate` to `waitingFeePerMinute`
- Remove `name` field or add it to backend
- Add missing fields to frontend form

### Issue #2: Missing Service Modes and Vehicle Types

**Problem:**

- No enum definitions exposed
- Frontend hardcodes values
- May not match backend validation

**Fix Required:**

- Expose valid service modes from backend
- Expose valid vehicle types from backend
- Use dropdowns with valid values

### Issue #3: Zone Dropdown Not Populated

**Problem:**

- Tariff form has `zoneId` dropdown
- Zones must be fetched and populated
- No zone selection UI implemented properly

**Fix Required:**

- Fetch zones when opening tariff form
- Populate zone dropdown with available zones
- Allow "No Zone" / "All Zones" option

---

## 📋 RECOMMENDED FIXES SUMMARY

### HIGH PRIORITY (P0) - Blocking Functionality

1. **Drivers: Fix field names**

   - Split `name` into `firstName`/`lastName` or parse it
   - Fix status casing consistency
   - Add password field or auto-generate

2. **Zones: Implement map drawing**

   - Install Leaflet: `npm install leaflet react-leaflet leaflet-draw`
   - Implement polygon drawing
   - Capture GeoJSON coordinates

3. **Tariffs: Fix field name mismatches**
   - Rename `serviceType` → `serviceMode`
   - Rename `waitingRate` → `waitingFeePerMinute`
   - Align all field names with backend

### MEDIUM PRIORITY (P1) - UX Issues

4. **Drivers: Clarify delete operation**

   - Change "Delete" button to "Deactivate"
   - Or implement true deletion
   - Add confirmation dialog explaining action

5. **Zones: Add zone types dropdown**

   - Define valid zone types
   - Create dropdown selector

6. **Tariffs: Populate zone dropdown**
   - Fetch available zones
   - Show zone names in dropdown

### LOW PRIORITY (P2) - Nice to Have

7. **All: Add better validation**

   - Client-side validation before submission
   - Show field-specific error messages
   - Highlight invalid fields

8. **All: Add loading states**
   - Show spinner during CRUD operations
   - Disable buttons during save
   - Prevent double-submission

---

## 🔧 NEXT STEPS

1. Create fixes for Drivers CRUD (field names, status, password)
2. Implement Leaflet map integration for Zones
3. Fix Tariffs field name mismatches
4. Test all CRUD operations end-to-end
5. Add proper validation and error handling

---

**Status**: Issues identified, fixes pending implementation
**Priority**: P0 fixes needed for basic functionality
