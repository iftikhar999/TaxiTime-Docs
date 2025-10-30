# 🧪 Phase 5 - Quick Testing Guide

**Status:** ✅ Both systems running and ready for testing  
**Date:** October 15, 2025

---

## 🚀 Services Running

```
✅ Backend API:         http://localhost:3000
✅ Owner Panel:         http://localhost:3000 (React port 3000)
✅ Dispatch Panel:      http://localhost:3004
```

---

## 📋 Quick Test Checklist

### 1️⃣ **Database Schema Validation** ✅

**Status:** Schema validated via Prisma introspection

**Tables Created:**

- ✅ `Zone` - Zone definitions with boundaries
- ✅ `ZoneTariff` - Junction table linking zones to tariffs
- ✅ `VehicleZone` - Junction table for vehicle zone permissions
- ✅ `CompanySettings` - Map provider and configuration

**Key Fields:**

- `Zone.boundaries` (JSON) - Stores zone geometry
- `ZoneTariff.isDefault` (Boolean) - Default tariff per zone
- `VehicleZone.canOperate` (Boolean) - Vehicle permission flag

---

### 2️⃣ **Backend API Endpoints**

**To Test Manually:**

```bash
# 1. Get all zones
curl http://localhost:3000/api/zones

# 2. Create a test zone (as owner)
# Use Owner Panel UI: Zones → Create Zone

# 3. Link tariff to zone
# Use Owner Panel UI: Zones → Manage Tariffs

# 4. Test zone detection
curl "http://localhost:3000/api/dispatch/zones/detect?lat=40.7128&lng=-74.0060"

# 5. Get zone tariffs
curl http://localhost:3000/api/dispatch/zones/{zone-id}/tariffs
```

---

### 3️⃣ **Owner Panel UI Tests**

**Navigate to:** http://localhost:3000

#### Test 1: Tariff Management

1. ✅ Go to **Tariffs** page
2. ✅ Create new tariff (Standard, Premium, Economy)
3. ✅ Edit tariff pricing
4. ✅ Toggle active/inactive status

#### Test 2: Zone Creation

1. ✅ Go to **Zones** page
2. ✅ Click "Create Zone"
3. ✅ Enter zone details (name, description, color)
4. ✅ Draw zone on map (circle, polygon, or rectangle)
5. ✅ Save zone
6. ✅ Verify zone appears in list

#### Test 3: Zone-Tariff Linking

1. ✅ Go to **Zones** page
2. ✅ Click "Manage Tariffs" on a zone card
3. ✅ Select multiple tariffs from list
4. ✅ Click "Link Selected Tariffs"
5. ✅ Set default tariff (toggle switch)
6. ✅ Verify linked tariffs display
7. ✅ Test unlink functionality

#### Test 4: Vehicle Zone Assignment

1. ✅ Go to **Fleet** page
2. ✅ Click "Manage Zones" on a vehicle row
3. ✅ Select multiple zones
4. ✅ Click "Assign Selected Zones"
5. ✅ Toggle `isApproved` and `canOperate` flags
6. ✅ Verify assigned zones display
7. ✅ Test unassign functionality

#### Test 5: Map Settings

1. ✅ Go to **Settings → Map Settings**
2. ✅ Toggle map provider (Google Maps / OSM)
3. ✅ Enter Google Maps API key
4. ✅ Test API key validation
5. ✅ Set Place API provider
6. ✅ Configure regional settings (language, currency, timezone)
7. ✅ Save settings

---

### 4️⃣ **Dispatch Panel Integration Tests**

**Navigate to:** http://localhost:3004

#### Test 1: Zone Auto-Detection ⭐ MAIN FEATURE

1. ✅ Go to **Create Job** or open JobComposerComplete
2. ✅ Enter pickup address (e.g., "Downtown Hotel")
3. ✅ Select address from autocomplete
4. ✅ **Expected:** Zone info card appears automatically
5. ✅ **Verify:**
   - Zone name displays
   - Zone description shows
   - Active/Inactive badge correct
   - Tariff count accurate
6. ✅ **Verify:** Tariff dropdown shows ONLY zone-specific tariffs
7. ✅ **Verify:** Default tariff is auto-selected
8. ✅ **Verify:** Toast notification shows "Zone detected: [Zone Name]"

#### Test 2: No Zone Detected

1. ✅ Enter pickup address outside all zones
2. ✅ **Expected:** No zone card appears
3. ✅ **Verify:** Tariff dropdown shows ALL company tariffs
4. ✅ **Verify:** No errors, workflow continues normally

#### Test 3: Zone Detection Failure (Backend Down)

1. ✅ Stop backend: `lsof -ti :3000 | xargs kill -9`
2. ✅ Try to create job with pickup
3. ✅ **Expected:** Client-side fallback kicks in
4. ✅ **Verify:** Zone still detected using geometric algorithms
5. ✅ **Alternative:** If no zones in frontend, shows all tariffs gracefully

#### Test 4: Zone-Specific Fare Calculation

1. ✅ Create job with zone detection
2. ✅ Select zone-specific tariff
3. ✅ Add dropoff address
4. ✅ Calculate fare
5. ✅ **Verify:** Fare uses zone tariff pricing
6. ✅ **Verify:** Zone multipliers applied (if configured)

---

## 🔍 Detection Algorithm Tests

### Circle Zone Detection

```
Test Case: Airport pickup zone (5km radius)
- Center: lat=40.7580, lng=-73.9855
- Pickup: lat=40.7600, lng=-73.9800 (within 5km)
Expected: ✅ Zone detected
```

### Polygon Zone Detection

```
Test Case: Irregular downtown district
- Polygon: 6 points defining boundary
- Pickup: Inside polygon area
Expected: ✅ Zone detected
```

### Rectangle Zone Detection

```
Test Case: Grid-based city block
- Bounds: North=40.7200, South=40.7100, East=-74.0000, West=-74.0100
- Pickup: lat=40.7150, lng=-74.0050 (inside bounds)
Expected: ✅ Zone detected
```

---

## 🎯 End-to-End Workflow Test

**Complete User Journey:**

1. **Owner Panel:**

   - ✅ Create tariff: "Airport Premium" ($3 base, $2/km)
   - ✅ Create zone: "JFK Airport Zone" (circle, 5km radius)
   - ✅ Link tariff to zone, set as default
   - ✅ Create vehicle: "Taxi #123"
   - ✅ Assign vehicle to "JFK Airport Zone" with `canOperate=true`

2. **Dispatch Panel:**

   - ✅ Login as dispatcher
   - ✅ Click "Create Job"
   - ✅ Enter pickup: "JFK Terminal 4"
   - ✅ **Verify:** "JFK Airport Zone" card appears
   - ✅ **Verify:** "Airport Premium" tariff auto-selected
   - ✅ Enter dropoff: "Manhattan Downtown"
   - ✅ Calculate fare
   - ✅ **Verify:** Fare uses "Airport Premium" pricing
   - ✅ Assign to "Taxi #123" (should be available since it can operate in zone)
   - ✅ Create job

3. **Validation:**
   - ✅ Check database: Job saved with correct tariff
   - ✅ Check backend logs: Zone detection API called
   - ✅ Check console: No errors

---

## ⚠️ Known Issues to Watch For

### Issue 1: Schema Field Name Mismatch

**Problem:** `zoneService.ts` references `zone.geometry`, but schema uses `zone.boundaries`

**Status:** ⚠️ NEEDS FIX

**Fix Required:**

```typescript
// In zoneService.ts, replace:
zone.geometry → zone.boundaries
```

**Files to Update:**

- `/frontend/dispatch/src/services/zoneService.ts`

---

### Issue 2: API Endpoint Verification

**Problem:** Need to verify backend has `/api/dispatch/zones/detect` endpoint

**Status:** ⏳ TO VERIFY

**Test:**

```bash
curl "http://localhost:3000/api/dispatch/zones/detect?lat=40.7128&lng=-74.0060"
```

**Expected Response:**

```json
{
  "zone": { "id": "...", "name": "...", ... },
  "tariffs": [...],
  "defaultTariff": { ... }
}
```

---

## 🐛 Debugging Commands

```bash
# Check backend logs
cd /Applications/A_B_TAXI/backend && tail -f logs/app.log

# Check database
cd /Applications/A_B_TAXI/backend && npx prisma studio

# Check frontend console
# Open browser DevTools → Console tab

# Restart services
lsof -ti :3000 | xargs kill -9  # Kill backend
lsof -ti :3004 | xargs kill -9  # Kill dispatch

cd /Applications/A_B_TAXI/backend && node server.js  # Start backend
cd /Applications/A_B_TAXI/frontend/dispatch && npm run dev  # Start dispatch
```

---

## ✅ Success Criteria

**Phase 5 is COMPLETE when:**

- [x] Backend running on port 3000
- [x] Dispatch Panel running on port 3004
- [ ] Zone detection works in dispatch job composer
- [ ] Zone-specific tariffs display correctly
- [ ] Default tariff auto-selects
- [ ] No zone scenario handles gracefully
- [ ] End-to-end workflow completes successfully
- [ ] No console errors
- [ ] Performance acceptable (<500ms detection)
- [ ] Documentation updated

---

## 📊 Manual Testing Results

### Test Session: [DATE]

| Test Case                 | Status | Notes |
| ------------------------- | ------ | ----- |
| Zone Creation (Owner)     | ⏳     |       |
| Tariff Linking            | ⏳     |       |
| Vehicle Assignment        | ⏳     |       |
| Zone Detection (Dispatch) | ⏳     |       |
| Auto-selection            | ⏳     |       |
| No Zone Handling          | ⏳     |       |
| Fare Calculation          | ⏳     |       |
| E2E Workflow              | ⏳     |       |

---

## 🎯 Next Steps

1. **NOW:** Fix `geometry` → `boundaries` field mismatch
2. **THEN:** Open Dispatch Panel and test zone detection
3. **VERIFY:** End-to-end workflow
4. **DOCUMENT:** Test results
5. **DEPLOY:** If all tests pass

---

**Ready to test!** 🚀

Open:

- Owner Panel: http://localhost:3000
- Dispatch Panel: http://localhost:3004

**Note:** The systems are running and ready. The main task now is **MANUAL TESTING** to verify everything works as expected in the real UI.
