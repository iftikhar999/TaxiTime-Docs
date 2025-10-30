# 🏗️ Tariff & Zone System Redesign - Implementation Plan

## 📋 Current Problems

### Current Schema (WRONG):

```prisma
model Zone {
  tariffId String?  // ❌ ONE zone → ONE tariff
  tariff   Tariff?
}

model Tariff {
  vehicleType VehicleType  // ❌ Tariff tied to vehicle type
  zones       Zone[]       // ❌ One-to-many relationship
}
```

**Issues:**

1. ❌ Zone can only have ONE tariff
2. ❌ Tariff is tied to vehicle type (not reusable)
3. ❌ Cannot link same tariff to multiple zones
4. ❌ No vehicle-zone relationship
5. ❌ No map provider toggle
6. ❌ API keys not managed per company

---

## ✅ New System Design

### 1. Database Schema Changes

```prisma
// ═══════════════════════════════════════════════════════════
// TARIFF - Independent pricing structure
// ═══════════════════════════════════════════════════════════
model Tariff {
  id                  String   @id @default(cuid())
  createdAt           DateTime @default(now())
  updatedAt           DateTime @updatedAt
  companyId           String

  // Basic Info
  name                String
  description         String?
  isActive            Boolean  @default(true)
  validFrom           DateTime?
  validTo             DateTime?

  // Pricing Structure
  baseFare            Decimal  @db.Decimal(10, 2)
  perKmRate           Decimal  @db.Decimal(10, 2)
  perMinuteRate       Decimal  @db.Decimal(10, 2)
  minimumFare         Decimal  @db.Decimal(10, 2)

  // Additional Fees
  waitingFee          Decimal? @db.Decimal(10, 2)
  airportFee          Decimal? @db.Decimal(10, 2)
  tollFee             Decimal? @db.Decimal(10, 2)
  extraStopFee        Decimal? @db.Decimal(10, 2)

  // Multipliers
  peakHourMultiplier  Decimal? @db.Decimal(3, 2)
  nightTimeMultiplier Decimal? @db.Decimal(3, 2)
  maxSurgeMultiplier  Decimal? @default(3.0) @db.Decimal(3, 2)

  // Relationships
  company             Company           @relation(fields: [companyId], references: [id])
  zoneTariffs         ZoneTariff[]      // ✅ Many-to-many with zones
  rides               Ride[]

  @@map("tariffs")
}

// ═══════════════════════════════════════════════════════════
// ZONE - Independent geographic area
// ═══════════════════════════════════════════════════════════
model Zone {
  id              String   @id @default(cuid())
  createdAt       DateTime @default(now())
  updatedAt       DateTime @updatedAt
  companyId       String

  // Basic Info
  name            String
  description     String?
  boundaries      Json     // GeoJSON polygon
  type            ZoneType @default(SERVICE_AREA)
  isActive        Boolean  @default(true)

  // Surge & Rules
  surgeMultiplier Decimal? @db.Decimal(3, 2)
  specialRules    Json?

  // Queue Management
  queue           Json?    @default("[]") // FIFO driver queue

  // Relationships
  company         Company       @relation(fields: [companyId], references: [id])
  zoneTariffs     ZoneTariff[]  // ✅ Many-to-many with tariffs
  vehicleZones    VehicleZone[] // ✅ Many-to-many with vehicles

  @@map("zones")
}

// ═══════════════════════════════════════════════════════════
// ZONE-TARIFF LINK - Many-to-many junction table
// ═══════════════════════════════════════════════════════════
model ZoneTariff {
  id              String   @id @default(cuid())
  createdAt       DateTime @default(now())

  zoneId          String
  tariffId        String

  // Priority & Overrides
  priority        Int      @default(0)      // Higher = preferred
  isDefault       Boolean  @default(false)  // Default tariff for zone

  // Time-based activation
  activeFrom      DateTime?
  activeTo        DateTime?

  // Day/Time rules
  daysOfWeek      String?  // "1,2,3,4,5" = Mon-Fri
  timeFrom        String?  // "09:00"
  timeTo          String?  // "17:00"

  // Relationships
  zone            Zone     @relation(fields: [zoneId], references: [id], onDelete: Cascade)
  tariff          Tariff   @relation(fields: [tariffId], references: [id], onDelete: Cascade)

  @@unique([zoneId, tariffId])
  @@index([zoneId])
  @@index([tariffId])
  @@map("zone_tariffs")
}

// ═══════════════════════════════════════════════════════════
// VEHICLE-ZONE LINK - Many-to-many junction table
// ═══════════════════════════════════════════════════════════
model VehicleZone {
  id              String   @id @default(cuid())
  createdAt       DateTime @default(now())

  vehicleId       String
  zoneId          String

  // Permission & Status
  isApproved      Boolean  @default(true)
  canOperate      Boolean  @default(true)

  // Time restrictions
  validFrom       DateTime?
  validTo         DateTime?

  // Relationships
  vehicle         Vehicle  @relation(fields: [vehicleId], references: [id], onDelete: Cascade)
  zone            Zone     @relation(fields: [zoneId], references: [id], onDelete: Cascade)

  @@unique([vehicleId, zoneId])
  @@index([vehicleId])
  @@index([zoneId])
  @@map("vehicle_zones")
}

// ═══════════════════════════════════════════════════════════
// COMPANY SETTINGS - Map provider & API keys
// ═══════════════════════════════════════════════════════════
model CompanySettings {
  id                    String   @id @default(cuid())
  createdAt             DateTime @default(now())
  updatedAt             DateTime @updatedAt
  companyId             String   @unique

  // Map Provider Configuration
  mapProvider           String   @default("OPENSTREETMAP") // "GOOGLE" | "OPENSTREETMAP"
  googleMapsApiKey      String?  // Encrypted in production

  // Place API Configuration
  placeApiProvider      String   @default("OPENSTREETMAP") // "GOOGLE" | "OPENSTREETMAP"

  // Other Settings
  defaultLanguage       String   @default("en")
  defaultCurrency       String   @default("USD")
  timezone              String   @default("UTC")

  // Relationships
  company               Company  @relation(fields: [companyId], references: [id])

  @@map("company_settings")
}
```

---

## 📦 Phase 1: Database Migration

### Step 1: Create Migration File

```bash
cd /Applications/A_B_TAXI/backend
npx prisma migrate dev --name refactor_tariff_zone_system
```

### Migration Steps:

1. Create `ZoneTariff` junction table
2. Create `VehicleZone` junction table
3. Create `CompanySettings` table
4. Migrate existing data:
   - Copy Zone.tariffId → ZoneTariff records
   - Remove Zone.tariffId field
   - Remove Tariff.vehicleType field
5. Update indexes

---

## 🔧 Phase 2: Backend API Updates

### 2.1 New API Endpoints

```javascript
// ═══════════════════════════════════════════════════════════
// TARIFF MANAGEMENT (Owner Panel)
// ═══════════════════════════════════════════════════════════

// Get all tariffs for company (independent)
GET    /api/owner/tariffs

// Create new tariff (no zone/vehicle dependency)
POST   /api/owner/tariffs

// Update tariff
PUT    /api/owner/tariffs/:id

// Delete tariff
DELETE /api/owner/tariffs/:id

// ═══════════════════════════════════════════════════════════
// ZONE-TARIFF LINKING
// ═══════════════════════════════════════════════════════════

// Get tariffs linked to a zone
GET    /api/owner/zones/:zoneId/tariffs

// Link tariff(s) to zone
POST   /api/owner/zones/:zoneId/tariffs
Body: { tariffIds: string[], isDefault?: boolean }

// Unlink tariff from zone
DELETE /api/owner/zones/:zoneId/tariffs/:tariffId

// Set default tariff for zone
PUT    /api/owner/zones/:zoneId/tariffs/:tariffId/default

// ═══════════════════════════════════════════════════════════
// VEHICLE-ZONE LINKING
// ═══════════════════════════════════════════════════════════

// Get zones for vehicle
GET    /api/owner/vehicles/:vehicleId/zones

// Link vehicle to zone(s)
POST   /api/owner/vehicles/:vehicleId/zones
Body: { zoneIds: string[] }

// Unlink vehicle from zone
DELETE /api/owner/vehicles/:vehicleId/zones/:zoneId

// Bulk assign zones to vehicle
PUT    /api/owner/vehicles/:vehicleId/zones/bulk
Body: { zoneIds: string[] }

// ═══════════════════════════════════════════════════════════
// COMPANY SETTINGS (Map Provider)
// ═══════════════════════════════════════════════════════════

// Get company settings
GET    /api/owner/settings

// Update map provider
PUT    /api/owner/settings/map-provider
Body: {
  mapProvider: "GOOGLE" | "OPENSTREETMAP",
  googleMapsApiKey?: string
}

// Test API key
POST   /api/owner/settings/test-api-key
Body: { apiKey: string }

// ═══════════════════════════════════════════════════════════
// JOB CREATION (Dispatch Panel)
// ═══════════════════════════════════════════════════════════

// Detect zone from coordinates
POST   /api/dispatch/zones/detect
Body: { latitude: number, longitude: number }
Response: { zone: Zone | null }

// Get tariffs for zone
GET    /api/dispatch/zones/:zoneId/tariffs
Response: { tariffs: Tariff[], hasDefault: boolean }

// Calculate fare with tariff
POST   /api/dispatch/calculate-fare
Body: {
  tariffId: string,
  pickupLat: number,
  pickupLng: number,
  dropoffLat: number,
  dropoffLng: number,
  zoneId?: string
}
Response: {
  baseFare: number,
  distanceFare: number,
  timeFare: number,
  totalFare: number,
  distance: number,
  duration: number
}
```

---

## 🎨 Phase 3: Owner Panel UI Updates

### 3.1 Tariff Management Page

**Location:** `/frontend/owner-panel/src/pages/Tariffs.js`

```jsx
// NEW FEATURES:
// 1. Create tariff WITHOUT vehicle type selection
// 2. List all tariffs (no grouping by vehicle)
// 3. Show zones linked to each tariff
// 4. Quick link/unlink zones
```

### 3.2 Zone Management Page

**Location:** `/frontend/owner-panel/src/pages/Zones.js`

```jsx
// NEW FEATURES:
// 1. Multi-select tariffs for zone
// 2. Set default tariff
// 3. Priority ordering
// 4. Time-based tariff rules
```

### 3.3 Vehicle Management Page

**Location:** `/frontend/owner-panel/src/pages/Vehicles.js`

```jsx
// NEW FEATURES:
// 1. Multi-select zones for vehicle
// 2. Show all assigned zones
// 3. Bulk zone assignment
```

### 3.4 Settings Page (New)

**Location:** `/frontend/owner-panel/src/pages/Settings.js`

```jsx
// NEW PAGE:
// 1. Map Provider Toggle (Google Maps / OpenStreetMap)
// 2. Google Maps API Key input
// 3. Test API Key button
// 4. Place API provider toggle
```

---

## 🚀 Phase 4: Dispatch Panel Updates

### 4.1 Job Creation Flow

```javascript
// NEW FLOW:
// 1. User enters pickup location → Geocode
// 2. Detect zone from pickup coordinates
// 3. Fetch tariffs for that zone
// 4. If no tariffs → fetch all company tariffs
// 5. User selects tariff
// 6. Calculate fare based on tariff + zone multipliers
// 7. Create job
```

### 4.2 Map Provider Toggle

```jsx
// Top bar button:
// [Google Maps] ←→ [OpenStreetMap]
//
// Switches:
// - Map tiles source
// - Geocoding API
// - Place autocomplete API
// - Distance calculation
```

---

## 📊 Data Flow Diagrams

### Job Creation with New System:

```
1. PICKUP LOCATION ENTERED
   ↓
2. GEOCODE (Get lat/lng)
   ↓
3. ZONE DETECTION
   POST /api/dispatch/zones/detect
   { latitude, longitude }
   ↓
4. FETCH TARIFFS
   GET /api/dispatch/zones/:zoneId/tariffs
   ↓
5. IF zone tariffs found:
     → Show zone tariffs (with default highlighted)
   ELSE:
     → Show all company tariffs
   ↓
6. USER SELECTS TARIFF
   ↓
7. CALCULATE FARE
   POST /api/dispatch/calculate-fare
   { tariffId, pickup, dropoff, zoneId }
   ↓
8. SHOW FARE BREAKDOWN
   - Base Fare
   - Distance Fare (km × rate)
   - Time Fare (min × rate)
   - Zone Surge (if applicable)
   - Total
   ↓
9. CREATE JOB
```

---

## 🔐 Security Considerations

### API Key Storage:

```javascript
// ❌ NEVER store plain text in database
googleMapsApiKey: "AIzaSyB...";

// ✅ Encrypt before storing
const crypto = require("crypto");
const algorithm = "aes-256-gcm";
const key = Buffer.from(process.env.ENCRYPTION_KEY, "hex");

function encrypt(text) {
  const iv = crypto.randomBytes(16);
  const cipher = crypto.createCipheriv(algorithm, key, iv);
  let encrypted = cipher.update(text, "utf8", "hex");
  encrypted += cipher.final("hex");
  const authTag = cipher.getAuthTag();
  return iv.toString("hex") + ":" + authTag.toString("hex") + ":" + encrypted;
}

function decrypt(encrypted) {
  const parts = encrypted.split(":");
  const iv = Buffer.from(parts[0], "hex");
  const authTag = Buffer.from(parts[1], "hex");
  const encryptedText = parts[2];
  const decipher = crypto.createDecipheriv(algorithm, key, iv);
  decipher.setAuthTag(authTag);
  let decrypted = decipher.update(encryptedText, "hex", "utf8");
  decrypted += decipher.final("utf8");
  return decrypted;
}
```

---

## 🧪 Testing Checklist

### Owner Panel:

- [ ] Create tariff without vehicle type
- [ ] Link tariff to multiple zones
- [ ] Unlink tariff from zone
- [ ] Set default tariff for zone
- [ ] Assign multiple zones to vehicle
- [ ] Toggle map provider
- [ ] Save Google Maps API key
- [ ] Test API key validation

### Dispatch Panel:

- [ ] Pickup location → Zone detection
- [ ] Zone has tariffs → Show zone tariffs
- [ ] Zone has no tariffs → Show all tariffs
- [ ] Select tariff → Calculate fare
- [ ] Fare updates on pickup/dropoff change
- [ ] Map provider toggle works
- [ ] Google Maps autocomplete works
- [ ] OpenStreetMap autocomplete works

---

## 📈 Migration Strategy

### 1. Backward Compatibility:

```javascript
// Support old format during transition
if (zone.tariffId) {
  // Create ZoneTariff record
  await prisma.zoneTariff.create({
    data: {
      zoneId: zone.id,
      tariffId: zone.tariffId,
      isDefault: true,
      priority: 1,
    },
  });
}
```

### 2. Data Migration Script:

```javascript
// scripts/migrate-tariff-zone-system.js
// - Migrate Zone.tariffId → ZoneTariff
// - Create default VehicleZone records
// - Create default CompanySettings
```

---

## 🎯 Implementation Order

1. ✅ **Database Schema** (1-2 hours)

   - Update schema.prisma
   - Create migration
   - Run migration

2. ✅ **Backend APIs** (4-6 hours)

   - Tariff CRUD (independent)
   - Zone-Tariff linking
   - Vehicle-Zone linking
   - Company settings
   - Zone detection
   - Fare calculation

3. ✅ **Owner Panel UI** (6-8 hours)

   - Tariff management
   - Zone-Tariff linking UI
   - Vehicle-Zone linking UI
   - Settings page (map provider)

4. ✅ **Dispatch Panel** (4-6 hours)

   - Zone detection on pickup
   - Tariff selection logic
   - Map provider toggle
   - Fare calculation

5. ✅ **Testing & Documentation** (2-3 hours)
   - Test all flows
   - Update documentation
   - Create user guide

**Total Estimated Time: 17-25 hours**

---

Would you like me to start with Phase 1 (Database Schema)?
