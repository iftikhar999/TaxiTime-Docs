# Zone & Tariff Management - Redesign Proposal 🗺️💰

## Current Problems

### Zone Management Issues:

1. ❌ **Poor Drawing Experience** - Basic Leaflet tools are not intuitive
2. ❌ **Difficult to Edit** - Editing existing zones requires redrawing
3. ❌ **No Visual Clarity** - Hard to see which areas are covered
4. ❌ **Limited Zone Features** - Only polygons, no circles or complex shapes
5. ❌ **No Zone Templates** - Can't quickly create common zones (airport, downtown, suburbs)
6. ❌ **Poor Data Representation** - Zone list doesn't show useful info at a glance

### Tariff Management Issues:

1. ❌ **Not Zone-Linked Visually** - Can't see which zones have which pricing
2. ❌ **Complex Form** - Too many fields, overwhelming
3. ❌ **No Templates** - Have to manually enter rates for each vehicle type
4. ❌ **No Time-Based Pricing** - Can't set different rates for peak hours
5. ❌ **No Visual Preview** - Can't see pricing structure at a glance
6. ❌ **Hard to Compare** - Can't easily compare tariffs across zones

---

## Proposed Solution - Modern Zone & Tariff System

### 🎯 Design Philosophy

- **Visual First**: Everything should be visible on the map
- **Drag & Drop**: Intuitive interaction, no complex forms
- **Templates**: Pre-built zones and pricing structures
- **Smart Linking**: Zones and tariffs work together seamlessly
- **Real-time Preview**: See changes immediately

---

## New Features Overview

### 📍 Zone Management 2.0

#### A. Enhanced Drawing Tools

```
┌─────────────────────────────────────────────────┐
│  🗺️ Interactive Map (Full Screen Option)       │
│                                                  │
│  Tools: 🔵 Circle  🔷 Polygon  ⬜ Rectangle    │
│         📍 Pin     ✏️ Edit     🗑️ Delete       │
│         📋 Templates  🎨 Style  📏 Measure      │
│                                                  │
│  ┌─────────────────────────────────────────┐   │
│  │                                          │   │
│  │     [Zone 1: Downtown - Active]         │   │
│  │     [Zone 2: Airport - Active]          │   │
│  │     [Zone 3: Suburbs - Inactive]        │   │
│  │                                          │   │
│  └─────────────────────────────────────────┘   │
└─────────────────────────────────────────────────┘
```

#### B. Zone Quick Actions Panel

```
┌────────────────────────────────────────┐
│ 🎯 Quick Create Zone                   │
├────────────────────────────────────────┤
│ 📍 City Center (5km radius)            │
│ ✈️ Airport Zone (pre-defined)          │
│ 🏢 Business District (polygon)         │
│ 🏘️ Residential Area (polygon)          │
│ 🌆 Suburbs (large circle)              │
│ ⚙️ Custom Zone...                      │
└────────────────────────────────────────┘
```

#### C. Zone Properties Card (Appears on Selection)

```
┌──────────────────────────────────────┐
│ ✏️ ZONE: Downtown Area               │
├──────────────────────────────────────┤
│ Name:       [Downtown              ] │
│ Type:       [Service Area    ▼]     │
│ Color:      [🔵 Blue         ▼]     │
│ Status:     [● Active        ⚫]     │
│                                      │
│ 📊 Zone Stats:                       │
│ • Area: 12.5 km²                     │
│ • Perimeter: 18.2 km                 │
│ • Active Tariffs: 3                  │
│ • Rides This Month: 1,234            │
│                                      │
│ 🎯 Quick Actions:                    │
│ [📋 Copy] [🗑️ Delete] [💰 Add Pricing]│
└──────────────────────────────────────┘
```

#### D. Zone Templates with Smart Suggestions

```javascript
// Pre-built zone templates
const ZONE_TEMPLATES = {
  CITY_CENTER: {
    name: "City Center",
    icon: "🏙️",
    type: "circle",
    radius: 5, // km
    suggestedPricing: {
      baseFare: 5.0,
      perKm: 1.5,
      priceMultiplier: 1.2,
    },
  },
  AIRPORT: {
    name: "Airport",
    icon: "✈️",
    type: "circle",
    radius: 3,
    suggestedPricing: {
      baseFare: 10.0,
      perKm: 2.0,
      airportFee: 5.0,
    },
  },
  SUBURBS: {
    name: "Suburbs",
    icon: "🏘️",
    type: "circle",
    radius: 15,
    suggestedPricing: {
      baseFare: 4.0,
      perKm: 1.2,
      priceMultiplier: 1.0,
    },
  },
};
```

---

### 💰 Tariff Management 2.0

#### A. Visual Pricing Builder

```
┌─────────────────────────────────────────────────┐
│  💰 Pricing Strategy Builder                    │
├─────────────────────────────────────────────────┤
│                                                  │
│  Step 1: Select Zone(s)                         │
│  ☑ Downtown  ☑ Airport  ☐ Suburbs              │
│                                                  │
│  Step 2: Choose Vehicle Types                   │
│  ☑ 🚗 Sedan   ☑ 🚙 SUV   ☐ 🚐 Van              │
│                                                  │
│  Step 3: Set Base Pricing                       │
│  ┌──────────────────────────────────┐          │
│  │ Template: [Standard City ▼]     │          │
│  └──────────────────────────────────┘          │
│                                                  │
│  Base Fare:       [$5.00  ] 💵                  │
│  Per Km Rate:     [$1.50  ] 📏                  │
│  Per Minute:      [$0.50  ] ⏱️                  │
│  Minimum Fare:    [$8.00  ] 💰                  │
│                                                  │
│  Step 4: Add Special Conditions (Optional)      │
│  ☐ Peak Hour Surge (1.5x) [7-9am, 5-7pm]       │
│  ☐ Weekend Pricing (+20%)                       │
│  ☐ Night Surcharge (+30%) [10pm-6am]           │
│  ☐ Airport Fee (+$5.00)                         │
│                                                  │
│  📊 Price Preview:                               │
│  10km ride: $20.00 (Off-peak) | $30.00 (Peak)  │
│                                                  │
│  [Cancel]  [💾 Save Pricing Strategy]           │
└─────────────────────────────────────────────────┘
```

#### B. Pricing Templates Library

```
┌────────────────────────────────────────┐
│ 📚 Pricing Templates                   │
├────────────────────────────────────────┤
│ ⭐ Standard City Pricing               │
│    Base: $5 | Km: $1.50 | Min: $0.50  │
│    [Use] [Edit]                        │
│                                        │
│ ✈️ Airport Premium                     │
│    Base: $10 | Km: $2 | Airport: $5   │
│    [Use] [Edit]                        │
│                                        │
│ 🌙 Night Shift (10pm-6am)             │
│    1.5x multiplier on all rates        │
│    [Use] [Edit]                        │
│                                        │
│ 🏙️ Downtown Rush Hour                 │
│    2x multiplier (7-9am, 5-7pm)        │
│    [Use] [Edit]                        │
│                                        │
│ [+ Create New Template]                │
└────────────────────────────────────────┘
```

#### C. Smart Pricing Matrix View

```
┌─────────────────────────────────────────────────────────┐
│  📊 Pricing Matrix Overview                             │
├─────────────────────────────────────────────────────────┤
│            │ Downtown  │ Airport   │ Suburbs   │        │
├────────────┼───────────┼───────────┼───────────┤        │
│ 🚗 Sedan   │ $5 + 1.5  │ $10 + 2   │ $4 + 1.2  │        │
│ 🚙 SUV     │ $7 + 2.0  │ $15 + 2.5 │ $6 + 1.5  │        │
│ 🚐 Van     │ $10 + 2.5 │ $20 + 3   │ $8 + 2.0  │        │
│ 🏎️ Luxury  │ $15 + 3.0 │ $25 + 4   │ $12 + 2.5 │        │
└─────────────────────────────────────────────────────────┘
   (Base + Per Km)

   Click any cell to edit • Color indicates status
   🟢 Active  🟡 Scheduled  🔴 Inactive
```

---

## Technical Implementation

### Database Schema Enhancements

```prisma
model CompanyZone {
  id                String   @id @default(cuid())
  companyId         String
  zoneName          String
  zoneType          String   // SERVICE_AREA, AIRPORT, DOWNTOWN, SUBURB, CUSTOM

  // Enhanced geometry support
  geometryType      String   // POLYGON, CIRCLE, RECTANGLE
  polygonGeojson    Json?    // For complex shapes
  centerPoint       Json?    // For circles: {lat, lng}
  radius            Float?   // For circles (in km)
  bounds            Json?    // For rectangles: {ne, sw}

  // Visual properties
  color             String   @default("#3B82F6")
  fillOpacity       Float    @default(0.3)
  strokeWeight      Int      @default(2)

  // Metadata
  priceMultiplier   Float    @default(1.0)
  pickupAllowed     Boolean  @default(true)
  dropoffAllowed    Boolean  @default(true)
  priority          Int      @default(0) // For overlapping zones
  icon              String?  // Emoji or icon name
  notes             String?

  // Stats (updated periodically)
  area              Float?   // in km²
  perimeter         Float?   // in km
  activeRides       Int      @default(0)
  totalRides        Int      @default(0)

  isActive          Boolean  @default(true)
  createdAt         DateTime @default(now())
  updatedAt         DateTime @updatedAt

  company           Company  @relation(fields: [companyId], references: [id])
  tariffs           CompanyTariff[]

  @@index([companyId])
  @@map("company_zones")
}

model CompanyTariff {
  id                      String    @id @default(cuid())
  companyId               String
  zoneId                  String?

  // Enhanced pricing structure
  name                    String    // "Downtown Peak", "Airport Premium"
  description             String?
  serviceMode             String    // TAXI, DELIVERY, COURIER
  vehicleType             String    // SEDAN, SUV, VAN, LUXURY

  // Base rates
  baseFare                Float
  perKmRate               Float
  perMinuteRate           Float
  minimumFare             Float

  // Additional fees
  waitingFeePerMinute     Float     @default(0)
  cancellationFee         Float     @default(0)
  bookingFee              Float     @default(0)
  airportFee              Float?

  // Time-based pricing
  peakHourMultiplier      Float?    // 1.5 = 150%
  peakHourStart           String?   // "07:00"
  peakHourEnd             String?   // "09:00"
  weekendMultiplier       Float?
  nightMultiplier         Float?    // 10pm-6am
  nightStart              String?
  nightEnd                String?

  // Date validity
  validFrom               DateTime?
  validTo                 DateTime?

  // Metadata
  priority                Int       @default(0)
  isActive                Boolean   @default(true)
  currency                String    @default("USD")
  taxRate                 Float     @default(0)

  createdAt               DateTime  @default(now())
  updatedAt               DateTime  @updatedAt

  company                 Company   @relation(fields: [companyId], references: [id])
  zone                    CompanyZone? @relation(fields: [zoneId], references: [id])

  @@index([companyId])
  @@index([zoneId])
  @@map("company_tariffs")
}

model PricingTemplate {
  id                String   @id @default(cuid())
  companyId         String
  name              String
  description       String?
  category          String   // STANDARD, AIRPORT, PEAK_HOUR, NIGHT, WEEKEND
  icon              String?

  // Template data
  templateData      Json     // Stores all pricing fields

  isPublic          Boolean  @default(false) // System templates
  usageCount        Int      @default(0)

  createdAt         DateTime @default(now())
  updatedAt         DateTime @updatedAt

  company           Company  @relation(fields: [companyId], references: [id])

  @@index([companyId])
  @@map("pricing_templates")
}
```

### Frontend Component Structure

```
src/pages/ZonesPricing/
├── index.js                    // Main container
├── components/
│   ├── ZoneMap/
│   │   ├── ZoneMap.js         // Interactive map component
│   │   ├── DrawingTools.js     // Enhanced drawing toolbar
│   │   ├── ZoneLayer.js        // Renders zones on map
│   │   └── ZonePopup.js        // Info popup on hover
│   │
│   ├── ZoneManagement/
│   │   ├── ZoneList.js         // List of all zones
│   │   ├── ZoneCard.js         // Individual zone display
│   │   ├── ZoneEditor.js       // Edit zone properties
│   │   ├── ZoneTemplates.js    // Quick zone creation
│   │   └── ZoneStats.js        // Zone statistics
│   │
│   ├── PricingManagement/
│   │   ├── PricingBuilder.js   // Step-by-step pricing creator
│   │   ├── PricingMatrix.js    // Grid view of all pricing
│   │   ├── PricingTemplate.js  // Template manager
│   │   ├── PricePreview.js     // Real-time price calculator
│   │   └── TimeBasedPricing.js // Peak/night/weekend rules
│   │
│   └── Shared/
│       ├── ColorPicker.js
│       ├── IconPicker.js
│       ├── GeometryTools.js
│       └── PriceFormatter.js
│
└── hooks/
    ├── useZones.js
    ├── useTariffs.js
    ├── useDrawing.js
    └── usePriceCalculator.js
```

---

## User Experience Flow

### Creating a New Zone - 3 Steps

**Step 1: Choose Method**

```
How would you like to create a zone?

[🎯 Use Template]  [✏️ Draw Custom]  [📍 Use Address]

Template Option:
├─ Select from library (Airport, Downtown, etc.)
├─ System places zone at suggested location
└─ User can adjust size/position

Draw Custom:
├─ Choose shape (Circle, Polygon, Rectangle)
├─ Click on map to draw
└─ System calculates area automatically

Use Address:
├─ Enter address or landmark
├─ Choose radius (1-50 km)
└─ System creates circular zone
```

**Step 2: Configure Zone**

```
Zone Properties:
• Name: [_______________]
• Type: [Dropdown: Service Area, Airport, etc.]
• Color: [Color picker with presets]
• Status: [Active/Inactive toggle]

Optional:
• Description
• Price multiplier
• Special rules
```

**Step 3: Add Pricing (Optional)**

```
Would you like to add pricing for this zone now?

[✅ Yes, create pricing]  [⏭️ Skip for now]

If Yes:
├─ Quick pricing wizard opens
├─ Select vehicle types
├─ Choose pricing template or custom
└─ Save all together
```

### Creating Tariff - Visual Approach

**Option A: Zone-First (Recommended)**

```
1. Click on zone on map
2. Zone card appears with "Add Pricing" button
3. Pricing builder opens with zone pre-selected
4. Choose vehicle types and rates
5. Save
```

**Option B: Pricing-First**

```
1. Click "Create New Tariff" button
2. Map highlights, prompting to select zone(s)
3. Select one or multiple zones
4. Choose vehicle types and rates
5. Apply to all selected zones
```

---

## API Enhancements

### New/Enhanced Endpoints

```javascript
// Zone Management
POST   /api/owner/zones                    // Create zone
GET    /api/owner/zones                    // List all zones
GET    /api/owner/zones/:id                // Get zone details
PUT    /api/owner/zones/:id                // Update zone
DELETE /api/owner/zones/:id                // Delete zone
POST   /api/owner/zones/:id/duplicate      // Duplicate zone
GET    /api/owner/zones/templates          // Get zone templates
POST   /api/owner/zones/from-template      // Create from template
GET    /api/owner/zones/:id/stats          // Get zone statistics

// Tariff Management
POST   /api/owner/tariffs                  // Create tariff
GET    /api/owner/tariffs                  // List all tariffs
GET    /api/owner/tariffs/:id              // Get tariff details
PUT    /api/owner/tariffs/:id              // Update tariff
DELETE /api/owner/tariffs/:id              // Delete tariff
POST   /api/owner/tariffs/bulk             // Create multiple tariffs
GET    /api/owner/tariffs/matrix           // Get pricing matrix
POST   /api/owner/tariffs/from-template    // Create from template

// Template Management
GET    /api/owner/pricing-templates        // List templates
POST   /api/owner/pricing-templates        // Create template
PUT    /api/owner/pricing-templates/:id    // Update template
DELETE /api/owner/pricing-templates/:id    // Delete template

// Price Calculation
POST   /api/owner/calculate-price          // Calculate price preview
GET    /api/owner/zones/at-location        // Find zone at coordinates
```

---

## UI Mockup - Main Screen Layout

```
┌────────────────────────────────────────────────────────────────┐
│ 🗺️ Zones & Pricing Management                      [Owner Panel]│
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│ ┌──────────────────┐  ┌───────────────────────────────────┐  │
│ │ 📍 ZONES (8)     │  │                                    │  │
│ ├──────────────────┤  │                                    │  │
│ │                  │  │         INTERACTIVE MAP            │  │
│ │ 🏙️ Downtown      │  │                                    │  │
│ │    Active • 3.2km²│ │    Shows all zones with colors    │  │
│ │    [$5+$1.50/km] │  │    Click to select/edit           │  │
│ │    [Edit] [💰]   │  │    Draw new zones                 │  │
│ │                  │  │                                    │  │
│ │ ✈️ Airport       │  │                                    │  │
│ │    Active • 1.8km²│ │                                    │  │
│ │    [$10+$2/km]   │  │                                    │  │
│ │    [Edit] [💰]   │  │                                    │  │
│ │                  │  │                                    │  │
│ │ 🏘️ Suburbs       │  │                                    │  │
│ │    Inactive • 45km│ │                                    │  │
│ │    [$4+$1.20/km] │  │                                    │  │
│ │    [Edit] [💰]   │  │                                    │  │
│ │                  │  │                                    │  │
│ │ [+ Add Zone]     │  └───────────────────────────────────┘  │
│ │ [📋 Templates]   │                                         │
│ └──────────────────┘  ┌───────────────────────────────────┐  │
│                       │ 💰 ACTIVE PRICING STRATEGIES (12) │  │
│ ┌──────────────────┐ ├───────────────────────────────────┤  │
│ │ 🔧 QUICK ACTIONS │ │ Downtown Sedan: $5 + $1.50/km     │  │
│ ├──────────────────┤ │ Airport SUV: $15 + $2.50/km       │  │
│ │ 🎯 Create Zone   │ │ Peak Hours: 1.5x multiplier       │  │
│ │ 💰 Add Pricing   │ │ [View All] [Add New]              │  │
│ │ 📊 View Matrix   │ └───────────────────────────────────┘  │
│ │ 📚 Templates     │                                         │
│ └──────────────────┘                                         │
└────────────────────────────────────────────────────────────────┘
```

---

## Implementation Plan

### Phase 1: Enhanced Zone Drawing (Week 1)

- [ ] Implement circle drawing tool
- [ ] Implement rectangle drawing tool
- [ ] Add color picker for zones
- [ ] Add zone templates system
- [ ] Improve edit mode UX
- [ ] Add zone duplication feature

### Phase 2: Visual Improvements (Week 2)

- [ ] Create zone card component with stats
- [ ] Add zone icons and custom colors
- [ ] Implement hover effects and popups
- [ ] Add zone search and filter
- [ ] Create zone list with thumbnails

### Phase 3: Pricing Builder (Week 3)

- [ ] Build step-by-step pricing wizard
- [ ] Create pricing templates system
- [ ] Implement time-based pricing
- [ ] Add price preview calculator
- [ ] Build pricing matrix view

### Phase 4: Integration & Polish (Week 4)

- [ ] Link zones with pricing visually
- [ ] Add bulk operations
- [ ] Implement analytics
- [ ] Add export/import functionality
- [ ] Performance optimization
- [ ] Mobile responsiveness

---

## Benefits of New System

### For Company Owners:

✅ **5x Faster** zone creation with templates  
✅ **Visual pricing** makes it easy to understand rates  
✅ **Template-based** pricing reduces errors  
✅ **Time-based rules** maximize revenue  
✅ **Matrix view** lets you compare all pricing at once  
✅ **Smart suggestions** help optimize pricing

### For Drivers:

✅ Clear zone boundaries on driver app  
✅ Know pricing before accepting ride  
✅ See surge/peak zones in real-time

### For Passengers:

✅ Transparent pricing  
✅ Know which zone they're in  
✅ Understand price variations

---

## Next Steps

1. **Review this proposal** and provide feedback
2. **Approve design** direction
3. **Start with Phase 1** - Enhanced drawing tools
4. **Iterate based on feedback**

Would you like me to:

- Start implementing Phase 1?
- Create interactive prototypes?
- Modify any aspect of the design?
- Add more features?

Let me know your thoughts! 🚀
