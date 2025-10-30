# Phase 5: Testing & Validation Plan

**Date:** October 15, 2025  
**Status:** 🔄 IN PROGRESS  
**Estimated Time:** 2-3 hours

---

## 📋 Table of Contents

1. [Testing Strategy](#testing-strategy)
2. [Database Integrity Tests](#database-integrity-tests)
3. [Backend API Tests](#backend-api-tests)
4. [Owner Panel UI Tests](#owner-panel-ui-tests)
5. [Dispatch Panel Integration Tests](#dispatch-panel-integration-tests)
6. [End-to-End Workflow Tests](#end-to-end-workflow-tests)
7. [Performance Tests](#performance-tests)
8. [Security Tests](#security-tests)
9. [Edge Cases & Error Handling](#edge-cases--error-handling)
10. [Test Results Summary](#test-results-summary)

---

## 🎯 Testing Strategy

### Testing Levels

```
┌─────────────────────────────────────┐
│ 1. DATABASE INTEGRITY               │ ← Foundation
├─────────────────────────────────────┤
│ 2. BACKEND API FUNCTIONALITY        │ ← Core Logic
├─────────────────────────────────────┤
│ 3. OWNER PANEL UI                   │ ← Configuration
├─────────────────────────────────────┤
│ 4. DISPATCH PANEL INTEGRATION       │ ← Usage
├─────────────────────────────────────┤
│ 5. END-TO-END WORKFLOWS             │ ← Complete Flow
└─────────────────────────────────────┘
```

### Test Categories

- ✅ **Smoke Tests**: Basic functionality works
- 🔍 **Functional Tests**: Features work as specified
- 🚀 **Performance Tests**: System handles load
- 🔒 **Security Tests**: Data protected properly
- 🐛 **Edge Cases**: Handles unusual scenarios
- 🔄 **Integration Tests**: Components work together

---

## 1. Database Integrity Tests

### 1.1 Schema Validation

**Test Cases:**

- [ ] **DB-001**: Verify `Zone` table exists with correct columns
  - Columns: id, companyId, name, description, color, isActive, type, geometry
  - Constraints: companyId foreign key, type enum validation
- [ ] **DB-002**: Verify `Tariff` table has new zone-related columns
  - New columns: zonePriorityMultiplier, requiresZoneApproval, validInZones
- [ ] **DB-003**: Verify `ZoneTariff` junction table exists
  - Columns: id, zoneId, tariffId, isDefault, priority
  - Foreign keys: zoneId → Zone.id, tariffId → Tariff.id
  - Unique constraint: (zoneId, tariffId)
- [ ] **DB-004**: Verify `VehicleZone` junction table exists
  - Columns: id, vehicleId, zoneId, isApproved, canOperate
  - Foreign keys: vehicleId → Vehicle.id, zoneId → Zone.id
  - Unique constraint: (vehicleId, zoneId)
- [ ] **DB-005**: Verify `CompanySettings` table exists
  - Columns: id, companyId, mapProvider, googleMapsApiKey, osmTileUrl, placeApiProvider, language, currency, timezone

### 1.2 Data Relationships

**Test Cases:**

- [ ] **DB-006**: Test Zone → ZoneTariff relationship (one-to-many)
  - Create zone → Link multiple tariffs → Verify relationship count
- [ ] **DB-007**: Test Tariff → ZoneTariff relationship (one-to-many)
  - Create tariff → Link to multiple zones → Verify relationship count
- [ ] **DB-008**: Test Vehicle → VehicleZone relationship (one-to-many)
  - Create vehicle → Assign to multiple zones → Verify relationship count
- [ ] **DB-009**: Test Zone cascade delete
  - Create zone with tariffs and vehicles → Delete zone → Verify cascades
- [ ] **DB-010**: Test default tariff uniqueness per zone
  - Create zone → Set tariff as default → Try setting another as default → Verify only one default

### 1.3 Data Migration Validation

**Test Cases:**

- [ ] **DB-011**: Verify old tariff data migrated correctly
  - Check if existing tariffs still accessible
  - Verify no data loss during migration
- [ ] **DB-012**: Verify old zone-related fields removed
  - Check Tariff table for removed columns (if any)
  - Verify Vehicle table for removed columns (if any)

**Commands to Run:**

```bash
# Connect to database
cd /Applications/A_B_TAXI/backend
npx prisma studio

# Or inspect via SQL
npx prisma db execute --stdin < test-queries.sql
```

---

## 2. Backend API Tests

### 2.1 Zone Management APIs

**Test Cases:**

- [ ] **API-001**: GET `/api/zones` - Fetch all zones
  - Expected: 200, array of zones filtered by company
- [ ] **API-002**: POST `/api/zones` - Create zone
  - Payload: Circle zone with valid geometry
  - Expected: 201, zone object with ID
- [ ] **API-003**: POST `/api/zones` - Create polygon zone
  - Payload: Polygon zone with coordinates array
  - Expected: 201, zone object with complex geometry
- [ ] **API-004**: POST `/api/zones` - Create rectangle zone
  - Payload: Rectangle zone with bounds
  - Expected: 201, zone object with bounds geometry
- [ ] **API-005**: PUT `/api/zones/:id` - Update zone
  - Payload: Changed name and color
  - Expected: 200, updated zone object
- [ ] **API-006**: DELETE `/api/zones/:id` - Delete zone
  - Expected: 200, zone removed from database
- [ ] **API-007**: GET `/api/zones/:id/tariffs` - Get zone tariffs
  - Expected: 200, array of linked tariffs with ZoneTariff data

### 2.2 Zone-Tariff Linking APIs

**Test Cases:**

- [ ] **API-008**: POST `/api/zones/:id/tariffs` - Link tariffs to zone
  - Payload: Array of tariff IDs
  - Expected: 201, array of ZoneTariff records
- [ ] **API-009**: PUT `/api/zones/:id/tariffs/:tariffId/default` - Set default tariff
  - Expected: 200, only this tariff is default for zone
- [ ] **API-010**: DELETE `/api/zones/:id/tariffs/:tariffId` - Unlink tariff
  - Expected: 200, ZoneTariff record removed
- [ ] **API-011**: Link same tariff twice to same zone
  - Expected: 409 or graceful handling (unique constraint)

### 2.3 Zone Detection APIs

**Test Cases:**

- [ ] **API-012**: GET `/api/dispatch/zones/detect` - Detect circle zone
  - Params: lat=40.7128, lng=-74.0060 (inside circle zone)
  - Expected: 200, zone object with tariffs
- [ ] **API-013**: GET `/api/dispatch/zones/detect` - Detect polygon zone
  - Params: Coordinates inside polygon
  - Expected: 200, zone object with tariffs
- [ ] **API-014**: GET `/api/dispatch/zones/detect` - Detect rectangle zone
  - Params: Coordinates inside rectangle
  - Expected: 200, zone object with tariffs
- [ ] **API-015**: GET `/api/dispatch/zones/detect` - No zone detected
  - Params: Coordinates outside all zones
  - Expected: 200, null zone with empty tariffs
- [ ] **API-016**: GET `/api/dispatch/zones/detect` - Invalid coordinates
  - Params: Invalid lat/lng
  - Expected: 400, error message
- [ ] **API-017**: Test overlapping zones
  - Create two overlapping zones
  - Detect in overlap area
  - Expected: Returns one zone (priority/first match)

### 2.4 Vehicle-Zone APIs

**Test Cases:**

- [ ] **API-018**: POST `/api/vehicles/:id/zones` - Assign zones to vehicle
  - Payload: Array of zone IDs
  - Expected: 201, array of VehicleZone records
- [ ] **API-019**: PUT `/api/vehicles/:id/zones/:zoneId` - Update vehicle zone permissions
  - Payload: { isApproved: true, canOperate: true }
  - Expected: 200, updated VehicleZone record
- [ ] **API-020**: DELETE `/api/vehicles/:id/zones/:zoneId` - Unassign zone from vehicle
  - Expected: 200, VehicleZone record removed
- [ ] **API-021**: GET `/api/vehicles/:id/zones` - Get vehicle zones
  - Expected: 200, array of assigned zones with permissions

### 2.5 Map Settings APIs

**Test Cases:**

- [ ] **API-022**: GET `/api/dispatch/map-settings` - Fetch settings
  - Expected: 200, CompanySettings object with map config
- [ ] **API-023**: PUT `/api/settings/map` - Update map settings
  - Payload: { mapProvider: "GOOGLE", googleMapsApiKey: "test-key" }
  - Expected: 200, updated settings
- [ ] **API-024**: POST `/api/settings/map/test-api-key` - Test API key
  - Payload: { apiKey: "valid-key" }
  - Expected: 200, { valid: true }
- [ ] **API-025**: POST `/api/settings/map/test-api-key` - Test invalid key
  - Payload: { apiKey: "invalid-key" }
  - Expected: 200, { valid: false, error: "..." }

**Commands to Run:**

```bash
# Start backend server
cd /Applications/A_B_TAXI/backend
npm start

# Use curl or Postman to test APIs
# Example:
curl http://localhost:3000/api/zones \
  -H "Authorization: Bearer YOUR_TOKEN"
```

---

## 3. Owner Panel UI Tests

### 3.1 Tariffs Page

**Test Cases:**

- [ ] **UI-001**: Navigate to Tariffs page
  - Click "Tariffs" in navigation
  - Expected: Tariffs page loads, shows tariff list
- [ ] **UI-002**: Create new tariff
  - Click "Create Tariff" button
  - Fill form: name, base fare, per km, per minute
  - Submit
  - Expected: Tariff created, appears in list
- [ ] **UI-003**: Edit existing tariff
  - Click edit icon on tariff
  - Modify values
  - Save
  - Expected: Tariff updated, changes reflected
- [ ] **UI-004**: Delete tariff
  - Click delete icon
  - Confirm deletion
  - Expected: Tariff removed from list

### 3.2 Zones Page

**Test Cases:**

- [ ] **UI-005**: Navigate to Zones page
  - Click "Zones" in navigation
  - Expected: Zones page loads, shows zone cards
- [ ] **UI-006**: Create circle zone
  - Click "Create Zone"
  - Select "Circle" type
  - Draw circle on map
  - Set name, description, color
  - Save
  - Expected: Zone created, card appears
- [ ] **UI-007**: Create polygon zone
  - Click "Create Zone"
  - Select "Polygon" type
  - Draw polygon on map (multiple points)
  - Save
  - Expected: Zone created with complex shape
- [ ] **UI-008**: Create rectangle zone
  - Click "Create Zone"
  - Select "Rectangle" type
  - Draw rectangle on map
  - Save
  - Expected: Zone created with bounds
- [ ] **UI-009**: Edit zone
  - Click edit icon on zone card
  - Modify name and color
  - Save
  - Expected: Zone updated, color changes reflected
- [ ] **UI-010**: Delete zone
  - Click delete icon
  - Confirm deletion
  - Expected: Zone removed, tariff links removed

### 3.3 Zone-Tariff Linking

**Test Cases:**

- [ ] **UI-011**: Open ZoneTariffManager modal
  - Click "Manage Tariffs" button on zone card
  - Expected: Modal opens with tariff checkboxes
- [ ] **UI-012**: Link multiple tariffs to zone
  - Check 3 tariffs
  - Click "Link Tariffs"
  - Expected: Tariffs linked, count updated on zone card
- [ ] **UI-013**: Set default tariff
  - Click star icon on a tariff
  - Expected: Star fills, other stars empty, badge shows "Default"
- [ ] **UI-014**: Unlink tariff from zone
  - Click "Unlink" button
  - Confirm
  - Expected: Tariff unlinked, count decreases
- [ ] **UI-015**: Close modal without saving
  - Open modal → Make changes → Click outside or X
  - Expected: Modal closes, changes not saved
- [ ] **UI-016**: Empty state when no tariffs linked
  - Open modal for new zone (no tariffs)
  - Expected: Shows "No tariffs linked yet" message

### 3.4 Fleet Zone Assignment

**Test Cases:**

- [ ] **UI-017**: Open VehicleZoneAssignment modal
  - Navigate to Fleet page
  - Click "Manage Zones" button on vehicle row
  - Expected: Modal opens with zone checkboxes
- [ ] **UI-018**: Assign multiple zones to vehicle
  - Check 3 zones
  - Click "Assign Zones"
  - Expected: Zones assigned, count updated
- [ ] **UI-019**: Toggle isApproved permission
  - Toggle switch for zone
  - Expected: Permission updated, switch state changes
- [ ] **UI-020**: Toggle canOperate permission
  - Toggle switch for zone
  - Expected: Permission updated, switch state changes
- [ ] **UI-021**: Unassign zone from vehicle
  - Click "Unassign" button
  - Confirm
  - Expected: Zone unassigned, count decreases
- [ ] **UI-022**: Empty state when no zones assigned
  - Open modal for new vehicle
  - Expected: Shows "No zones assigned yet" message

### 3.5 Map Settings Page

**Test Cases:**

- [ ] **UI-023**: Navigate to Map Settings
  - Click "Settings" → "Map Settings" in navigation
  - Expected: Map Settings page loads
- [ ] **UI-024**: Switch map provider to Google Maps
  - Select "Google Maps" radio button
  - Enter API key
  - Click "Save"
  - Expected: Settings saved, success message
- [ ] **UI-025**: Test Google Maps API key
  - Enter API key
  - Click "Test API Key" button
  - Expected: Shows validation result (valid/invalid)
- [ ] **UI-026**: Switch map provider to OpenStreetMap
  - Select "OpenStreetMap" radio button
  - Enter tile URL (optional)
  - Save
  - Expected: Settings saved, API key field hidden
- [ ] **UI-027**: Change Place API provider
  - Select different provider from dropdown
  - Expected: Updates saved
- [ ] **UI-028**: Update regional settings
  - Change language, currency, timezone
  - Save
  - Expected: Settings updated, reflected in UI

**Commands to Run:**

```bash
# Start Owner Panel
cd /Applications/A_B_TAXI/frontend/owner-panel
npm start
# Opens on http://localhost:3000

# Login credentials (replace with actual)
# Email: owner@test.com
# Password: password123
```

---

## 4. Dispatch Panel Integration Tests

### 4.1 Zone Detection in Job Composer

**Test Cases:**

- [ ] **DISP-001**: Open Job Composer
  - Navigate to Dispatch Panel
  - Click "Create New Job"
  - Expected: JobComposerComplete component loads
- [ ] **DISP-002**: Enter pickup address in circle zone
  - Type address inside a circle zone
  - Select from dropdown
  - Expected: Zone detected, info card appears
- [ ] **DISP-003**: Enter pickup address in polygon zone
  - Type address inside a polygon zone
  - Select from dropdown
  - Expected: Zone detected with correct name
- [ ] **DISP-004**: Enter pickup address in rectangle zone
  - Type address inside a rectangle zone
  - Select from dropdown
  - Expected: Zone detected with correct geometry
- [ ] **DISP-005**: Enter pickup address outside all zones
  - Type address in unzoned area
  - Select from dropdown
  - Expected: No zone detected, shows all tariffs
- [ ] **DISP-006**: Zone detection loading state
  - Enter address
  - Expected: "Detecting zone..." animation shows briefly

### 4.2 Zone Info Display

**Test Cases:**

- [ ] **DISP-007**: Zone card displays correct info
  - Detect zone
  - Expected: Card shows name, description, color icon, active badge
- [ ] **DISP-008**: Zone card shows tariff count
  - Detect zone with 3 tariffs
  - Expected: Card shows "3 tariffs available"
- [ ] **DISP-009**: Zone card shows active status
  - Detect active zone
  - Expected: Green "Active" badge
- [ ] **DISP-010**: Zone card shows inactive status
  - Detect inactive zone (if possible)
  - Expected: Gray "Inactive" badge

### 4.3 Zone-Specific Tariff Selection

**Test Cases:**

- [ ] **DISP-011**: Tariff dropdown shows zone tariffs only
  - Detect zone with 3 linked tariffs
  - Expected: Dropdown shows only those 3 tariffs
- [ ] **DISP-012**: Default tariff auto-selected
  - Detect zone with default tariff set
  - Expected: Default tariff pre-selected in dropdown
- [ ] **DISP-013**: Tariff marked with "(Default)" in dropdown
  - Detect zone
  - Open tariff dropdown
  - Expected: Default tariff has "(Default)" suffix
- [ ] **DISP-014**: Dropdown label shows "(Zone-specific)"
  - Detect zone
  - Expected: Label reads "Select Tariff (Zone-specific)"
- [ ] **DISP-015**: Manual tariff override works
  - Auto-selected default tariff
  - Change to different tariff
  - Expected: Selection changes successfully
- [ ] **DISP-016**: No zone detected shows all tariffs
  - Enter address outside zones
  - Expected: Dropdown shows all company tariffs

### 4.4 Fallback Detection

**Test Cases:**

- [ ] **DISP-017**: Backend API failure triggers client-side detection
  - Stop backend server
  - Enter pickup address
  - Expected: Client-side detection attempts (may fail gracefully)
- [ ] **DISP-018**: Client-side circle detection works
  - Use client-side detection
  - Enter coordinates in circle zone
  - Expected: Zone detected correctly
- [ ] **DISP-019**: Client-side polygon detection works
  - Use client-side detection
  - Enter coordinates in polygon zone
  - Expected: Zone detected with ray casting
- [ ] **DISP-020**: Client-side rectangle detection works
  - Use client-side detection
  - Enter coordinates in rectangle zone
  - Expected: Zone detected with bounds check

**Commands to Run:**

```bash
# Start Dispatch Panel
cd /Applications/A_B_TAXI/frontend/dispatch
npm run dev
# Opens on http://localhost:3005

# Login credentials
# Email: dispatcher@test.com
# Password: password123
```

---

## 5. End-to-End Workflow Tests

### 5.1 Complete Zone Setup Workflow

**Test Case: E2E-001**

**Scenario:** Owner creates zone, links tariffs, assigns vehicles, dispatcher creates job

**Steps:**

1. **Owner Panel - Create Tariffs**

   - [ ] Login to Owner Panel
   - [ ] Navigate to Tariffs page
   - [ ] Create tariff "Standard" (base: $5, per km: $2, per min: $0.5)
   - [ ] Create tariff "Premium" (base: $8, per km: $3, per min: $0.8)
   - [ ] Create tariff "Economy" (base: $3, per km: $1.5, per min: $0.3)
   - [ ] Verify all tariffs appear in list

2. **Owner Panel - Create Zone**

   - [ ] Navigate to Zones page
   - [ ] Click "Create Zone"
   - [ ] Select "Circle" type
   - [ ] Draw circle on map (e.g., Downtown area)
   - [ ] Set name: "Downtown Zone"
   - [ ] Set description: "Central business district"
   - [ ] Set color: Blue (#4F46E5)
   - [ ] Save zone
   - [ ] Verify zone card appears

3. **Owner Panel - Link Tariffs to Zone**

   - [ ] Click "Manage Tariffs" on Downtown Zone
   - [ ] Check "Standard" and "Premium" tariffs
   - [ ] Click "Link Tariffs"
   - [ ] Set "Premium" as default (click star)
   - [ ] Verify zone card shows "2 tariffs"
   - [ ] Close modal

4. **Owner Panel - Assign Zone to Vehicle**

   - [ ] Navigate to Fleet page
   - [ ] Find vehicle "ABC-123"
   - [ ] Click "Manage Zones" button
   - [ ] Check "Downtown Zone"
   - [ ] Click "Assign Zones"
   - [ ] Toggle "Can Operate" to ON
   - [ ] Toggle "Is Approved" to ON
   - [ ] Verify assignment count updates
   - [ ] Close modal

5. **Dispatch Panel - Create Job with Zone Detection**

   - [ ] Login to Dispatch Panel
   - [ ] Click "Create New Job"
   - [ ] Enter customer name: "John Doe"
   - [ ] Enter pickup address inside Downtown Zone
   - [ ] Expected: Zone detected automatically
   - [ ] Verify zone card appears: "Downtown Zone"
   - [ ] Verify tariff dropdown shows only Standard & Premium
   - [ ] Verify "Premium (Default)" is auto-selected
   - [ ] Enter dropoff address
   - [ ] Select vehicle "ABC-123"
   - [ ] Expected: Fare calculated with Premium tariff
   - [ ] Submit job
   - [ ] Verify job created successfully

6. **Verify Data Persistence**
   - [ ] Refresh Dispatch Panel
   - [ ] View created job
   - [ ] Verify zone and tariff info saved correctly

**Expected Outcome:** ✅ Complete workflow executes without errors, zone detection works, tariff auto-selection works, job created with correct pricing.

---

### 5.2 Multiple Zones Workflow

**Test Case: E2E-002**

**Scenario:** Create multiple zones with different geometries

**Steps:**

1. **Create Circle Zone (Airport)**

   - [ ] Name: "Airport Zone"
   - [ ] Type: Circle
   - [ ] Center: Airport coordinates
   - [ ] Radius: 5km
   - [ ] Link tariff: "Premium"

2. **Create Polygon Zone (Downtown)**

   - [ ] Name: "Downtown Zone"
   - [ ] Type: Polygon
   - [ ] Draw irregular shape around downtown
   - [ ] Link tariffs: "Standard", "Premium"

3. **Create Rectangle Zone (Suburbs)**

   - [ ] Name: "Suburban Zone"
   - [ ] Type: Rectangle
   - [ ] Draw rectangle covering suburbs
   - [ ] Link tariff: "Economy"

4. **Test Detection for Each Zone**
   - [ ] Enter pickup in Airport → Detects Airport Zone
   - [ ] Enter pickup in Downtown → Detects Downtown Zone
   - [ ] Enter pickup in Suburbs → Detects Suburban Zone
   - [ ] Enter pickup outside all zones → No zone detected

**Expected Outcome:** ✅ All zones detected correctly based on geometry type.

---

### 5.3 Zone Priority Test (Overlapping Zones)

**Test Case: E2E-003**

**Scenario:** Test behavior when zones overlap

**Steps:**

1. **Create Overlapping Zones**

   - [ ] Create "Zone A" (circle, center: lat 40.7128, lng -74.0060, radius: 3km)
   - [ ] Create "Zone B" (circle, center: lat 40.7148, lng -74.0080, radius: 3km)
   - [ ] Zones overlap in middle area

2. **Test Detection in Overlap Area**

   - [ ] Enter pickup in overlap area
   - [ ] Expected: One zone is detected (priority-based or first match)
   - [ ] Document which zone is detected

3. **Test Priority with Different Types**
   - [ ] Create polygon zone overlapping circle zone
   - [ ] Test detection
   - [ ] Document priority behavior

**Expected Outcome:** ✅ System handles overlaps gracefully, documents priority rules.

---

## 6. Performance Tests

### 6.1 Zone Detection Performance

**Test Cases:**

- [ ] **PERF-001**: Detection speed with 10 zones
  - Create 10 zones
  - Measure detection time
  - Expected: < 500ms
- [ ] **PERF-002**: Detection speed with 50 zones
  - Create 50 zones
  - Measure detection time
  - Expected: < 1000ms
- [ ] **PERF-003**: Client-side detection performance
  - Test with 10 zones
  - Measure client-side algorithm time
  - Expected: < 200ms

### 6.2 UI Responsiveness

**Test Cases:**

- [ ] **PERF-004**: Zone card rendering time
  - Load Zones page with 20 zones
  - Measure render time
  - Expected: < 1 second
- [ ] **PERF-005**: Tariff dropdown population
  - Load 50 tariffs into dropdown
  - Measure time to open dropdown
  - Expected: < 300ms

### 6.3 API Response Times

**Test Cases:**

- [ ] **PERF-006**: GET /api/zones response time
  - Fetch all zones
  - Expected: < 500ms
- [ ] **PERF-007**: POST /api/zones response time
  - Create new zone
  - Expected: < 700ms
- [ ] **PERF-008**: Zone detection API response
  - Call /api/dispatch/zones/detect
  - Expected: < 400ms

---

## 7. Security Tests

### 7.1 Authentication & Authorization

**Test Cases:**

- [ ] **SEC-001**: Unauthenticated access blocked
  - Call API without token
  - Expected: 401 Unauthorized
- [ ] **SEC-002**: Company data isolation
  - User from Company A tries to access Company B's zones
  - Expected: 403 Forbidden or empty results
- [ ] **SEC-003**: Owner-only actions protected
  - Dispatcher tries to create zone
  - Expected: 403 Forbidden
- [ ] **SEC-004**: Dispatcher-only actions protected
  - Guest tries to access dispatch panel
  - Expected: Redirect to login

### 7.2 Input Validation

**Test Cases:**

- [ ] **SEC-005**: SQL injection in zone name
  - Try creating zone with SQL in name field
  - Expected: Sanitized or rejected
- [ ] **SEC-006**: XSS in zone description
  - Try creating zone with script tags
  - Expected: Sanitized or rejected
- [ ] **SEC-007**: Invalid geometry data
  - POST zone with malformed geometry
  - Expected: 400 Bad Request

### 7.3 API Key Security

**Test Cases:**

- [ ] **SEC-008**: API key stored encrypted
  - Save Google Maps API key
  - Check database
  - Expected: Key is encrypted/hashed
- [ ] **SEC-009**: API key not exposed in responses
  - GET map settings
  - Expected: Key masked or not included

---

## 8. Edge Cases & Error Handling

### 8.1 Data Edge Cases

**Test Cases:**

- [ ] **EDGE-001**: Zone with no tariffs linked
  - Create zone without linking tariffs
  - Detect zone in dispatch
  - Expected: Zone detected, shows "0 tariffs available", allows all tariffs
- [ ] **EDGE-002**: Zone with all tariffs unlinked
  - Link tariffs → Unlink all
  - Expected: Zone exists but empty tariff list
- [ ] **EDGE-003**: Vehicle with no zones assigned
  - Try creating job with unassigned vehicle
  - Expected: Works (no zone restriction) or appropriate warning
- [ ] **EDGE-004**: Inactive zone detection
  - Create zone → Set isActive = false
  - Try detecting
  - Expected: Zone not detected (only active zones)
- [ ] **EDGE-005**: Default tariff deleted
  - Set tariff as default → Delete tariff
  - Expected: Zone has no default, shows warning

### 8.2 UI Edge Cases

**Test Cases:**

- [ ] **EDGE-006**: Empty states render correctly
  - New account with no zones
  - Expected: Shows "No zones yet" message
- [ ] **EDGE-007**: Very long zone name
  - Create zone with 200-character name
  - Expected: Truncates with ellipsis in card
- [ ] **EDGE-008**: Special characters in zone name
  - Name: "Zone #1 (Test) & Special"
  - Expected: Displays correctly, no rendering issues
- [ ] **EDGE-009**: Map doesn't load
  - Block map API
  - Expected: Shows error message, doesn't break page

### 8.3 Network Edge Cases

**Test Cases:**

- [ ] **EDGE-010**: Backend offline during job creation
  - Stop backend
  - Try creating job
  - Expected: Graceful error, retry option
- [ ] **EDGE-011**: Slow API response
  - Simulate 5-second delay
  - Expected: Loading indicator shows, doesn't hang
- [ ] **EDGE-012**: Timeout handling
  - API takes > 30 seconds
  - Expected: Timeout error, user can retry

### 8.4 Concurrent Actions

**Test Cases:**

- [ ] **EDGE-013**: Two users edit same zone
  - User A opens edit modal
  - User B edits and saves
  - User A tries to save
  - Expected: Conflict detected or last-write-wins
- [ ] **EDGE-014**: Multiple tariff links simultaneously
  - Link tariffs from two browsers
  - Expected: All links created or appropriate error

---

## 9. Browser & Device Compatibility

### 9.1 Browser Testing

**Test Cases:**

- [ ] **COMPAT-001**: Chrome (latest)
- [ ] **COMPAT-002**: Firefox (latest)
- [ ] **COMPAT-003**: Safari (latest)
- [ ] **COMPAT-004**: Edge (latest)

### 9.2 Responsive Design

**Test Cases:**

- [ ] **RESP-001**: Desktop (1920x1080)
- [ ] **RESP-002**: Laptop (1366x768)
- [ ] **RESP-003**: Tablet (768x1024)
- [ ] **RESP-004**: Mobile (375x667)

---

## 10. Test Results Summary

### Test Execution Log

| Test ID  | Test Name            | Status     | Notes | Date |
| -------- | -------------------- | ---------- | ----- | ---- |
| DB-001   | Zone table schema    | ⏳ Pending |       |      |
| DB-002   | Tariff table columns | ⏳ Pending |       |      |
| API-001  | GET /api/zones       | ⏳ Pending |       |      |
| UI-001   | Navigate to Tariffs  | ⏳ Pending |       |      |
| DISP-001 | Open Job Composer    | ⏳ Pending |       |      |
| E2E-001  | Complete workflow    | ⏳ Pending |       |      |

### Summary Statistics

```
Total Test Cases: ~100
Passed: 0
Failed: 0
Skipped: 0
In Progress: 0

Pass Rate: 0%
```

### Critical Issues Found

_None yet - testing not started_

### Recommendations

_To be filled after testing_

---

## 📝 Testing Checklist

### Phase 5.1: Documentation ✅

- [x] Create testing plan document
- [x] Define test cases for all features
- [x] Set up test execution log

### Phase 5.2: Database Tests ⏳

- [ ] Verify schema structure
- [ ] Test data relationships
- [ ] Validate migration

### Phase 5.3: Backend Tests ⏳

- [ ] Test zone management APIs
- [ ] Test zone-tariff linking
- [ ] Test zone detection
- [ ] Test vehicle-zone APIs
- [ ] Test map settings

### Phase 5.4: Owner Panel Tests ⏳

- [ ] Test tariff management
- [ ] Test zone management
- [ ] Test zone-tariff linking UI
- [ ] Test fleet zone assignment
- [ ] Test map settings UI

### Phase 5.5: Dispatch Tests ⏳

- [ ] Test zone detection in job composer
- [ ] Test zone info display
- [ ] Test tariff auto-selection
- [ ] Test fallback detection

### Phase 5.6: E2E Tests ⏳

- [ ] Complete workflow test
- [ ] Multiple zones test
- [ ] Overlapping zones test

### Phase 5.7: Performance & Security ⏳

- [ ] Performance benchmarks
- [ ] Security validation
- [ ] Edge case handling

---

## 🚀 Next Steps

1. **Start Database Integrity Tests** - Verify schema and relationships
2. **Backend API Testing** - Test all endpoints with various scenarios
3. **UI Testing** - Manual testing of all Owner Panel features
4. **Integration Testing** - Test Dispatch Panel zone detection
5. **End-to-End Testing** - Complete workflow validation
6. **Document Results** - Update test execution log
7. **Fix Issues** - Address any bugs found
8. **Final Validation** - Confirm all tests pass

---

**Testing Started:** [Date]  
**Testing Completed:** [Date]  
**Total Time:** [Hours]  
**Final Status:** ⏳ IN PROGRESS
