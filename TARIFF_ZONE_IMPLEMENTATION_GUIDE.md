# 🚦 TARIFF & ZONE SYSTEM REDESIGN - IMPLEMENTATION GUIDE

## ⚠️ **CRITICAL: Read Before Starting**

This is a **MAJOR architectural change** that will:

- ✅ Make tariffs independent of zones and vehicles
- ✅ Enable many-to-many relationships (Zone ↔ Tariff, Vehicle ↔ Zone)
- ✅ Add map provider toggle functionality
- ✅ Add Google Maps API key management per company

---

## 📊 **Current vs New System**

### **BEFORE (Current - WRONG):**

```
Zone → ONE Tariff (One-to-One)
Tariff → Vehicle Type (Tightly Coupled)
No Vehicle-Zone relationship
No map provider toggle
No API key management
```

### **AFTER (New - CORRECT):**

```
Zone ↔ Multiple Tariffs (Many-to-Many via ZoneTariff)
Tariff = Independent pricing (No vehicle dependency)
Vehicle ↔ Multiple Zones (Many-to-Many via VehicleZone)
Map Provider = Toggle (Google Maps / OpenStreetMap)
API Keys = Managed per company (Encrypted)
```

---

## 🎯 **Implementation Phases**

### **Phase 1: Database Schema** ⏰ 1-2 hours

- [ ] Update schema.prisma
- [ ] Create junction tables (ZoneTariff, VehicleZone, CompanySettings)
- [ ] Remove old fields (Zone.tariffId, Tariff.vehicleType)
- [ ] Generate migration
- [ ] Create data migration script

### **Phase 2: Backend APIs** ⏰ 4-6 hours

- [ ] Tariff CRUD (independent)
- [ ] Zone-Tariff linking endpoints
- [ ] Vehicle-Zone linking endpoints
- [ ] Company settings endpoints
- [ ] Zone detection service
- [ ] Fare calculation service (with zone support)
- [ ] Map provider abstraction

### **Phase 3: Owner Panel UI** ⏰ 6-8 hours

- [ ] Redesign Tariff page (remove vehicle type)
- [ ] Zone-Tariff linking UI
- [ ] Vehicle-Zone assignment UI
- [ ] Settings page (map provider + API key)
- [ ] Test API key functionality

### **Phase 4: Dispatch Panel** ⏰ 4-6 hours

- [ ] Job creation with zone detection
- [ ] Tariff selection logic
- [ ] Map provider toggle button
- [ ] Google Maps integration
- [ ] Fare calculation with zone multipliers

### **Phase 5: Testing** ⏰ 2-3 hours

- [ ] Unit tests
- [ ] Integration tests
- [ ] E2E testing
- [ ] Load testing

**Total: 17-25 hours**

---

## 🔐 **SECURITY NOTES**

### **Google Maps API Key Storage:**

**❌ NEVER DO THIS:**

```javascript
// Storing plain text in database
googleMapsApiKey: "AIzaSyBxxxxxxxxxxxxxxxxxxxxxxxx";
```

**✅ ALWAYS DO THIS:**

```javascript
// Encrypt before storing
const encryptedKey = encryptApiKey(googleMapsApiKey);

// Decrypt when needed
const googleMapsApiKey = decryptApiKey(encryptedKey);
```

**Environment Variable Required:**

```bash
# Add to .env
ENCRYPTION_KEY=<64-character-hex-string>

# Generate one with:
node -e "console.log(require('crypto').randomBytes(32).toString('hex'))"
```

---

## 📝 **Database Schema Changes**

### **New Tables:**

1. **`zone_tariffs`** - Junction table for Zone ↔ Tariff

   - Enables many-to-many relationship
   - Supports default tariff per zone
   - Priority ordering
   - Time-based rules

2. **`vehicle_zones`** - Junction table for Vehicle ↔ Zone

   - Enables many-to-many relationship
   - Vehicle can operate in multiple zones
   - Time-based restrictions

3. **`company_settings`** - Company configuration
   - Map provider selection
   - Google Maps API key (encrypted)
   - Place API provider
   - Other settings

### **Modified Tables:**

1. **`zones`**

   - ❌ Remove: `tariffId` field
   - ❌ Remove: `tariff` relation
   - ✅ Add: `zoneTariffs` relation (many)
   - ✅ Add: `vehicleZones` relation (many)

2. **`tariffs`**

   - ❌ Remove: `vehicleType` field
   - ❌ Remove: `zones` relation (old one-to-many)
   - ✅ Add: `zoneTariffs` relation (many)

3. **`companies`**

   - ✅ Add: `settings` relation

4. **`vehicles`**
   - ✅ Add: `vehicleZones` relation (many)

---

## 🔄 **Data Migration Strategy**

### **Migration Script: `scripts/migrate-tariff-zone-system.js`**

```javascript
// 1. Migrate existing Zone.tariffId → ZoneTariff
// 2. Set existing tariffs as default for their zones
// 3. Create default CompanySettings for all companies
// 4. Remove orphaned data
// 5. Validate migration success
```

### **Backward Compatibility:**

During transition period (1 week):

- Keep old endpoints working
- Support both old and new format
- Log deprecation warnings
- After 1 week: Remove old endpoints

---

## 🎨 **UI/UX Changes**

### **Owner Panel:**

#### **Tariffs Page:**

```
BEFORE:
- Grouped by vehicle type
- "Create Tariff" → Requires vehicle selection

AFTER:
- Flat list (no grouping)
- "Create Tariff" → No vehicle selection needed
- Shows zones linked to each tariff
- Quick "Link to Zone" button
```

#### **Zones Page:**

```
BEFORE:
- Select ONE tariff dropdown

AFTER:
- Multi-select tariffs
- Set default tariff (⭐ badge)
- Priority ordering (drag & drop)
- Time-based rules
```

#### **Vehicles Page:**

```
BEFORE:
- No zone assignment

AFTER:
- "Assigned Zones" section
- Multi-select zone assignment
- Bulk zone operations
```

#### **Settings Page (NEW):**

```
- Map Provider Toggle
  ○ Google Maps
  ○ OpenStreetMap
- Google Maps API Key input
- Test API Key button
- Place API Provider Toggle
```

### **Dispatch Panel:**

#### **Job Creation Flow:**

```
BEFORE:
- Select tariff manually
- No zone awareness

AFTER:
1. Enter pickup location
2. 🎯 Auto-detect zone
3. Show zone tariffs (or all if none)
4. Calculate fare with zone multipliers
5. Create job
```

#### **Map Provider Toggle:**

```
Top-right corner button:
┌────────────────────────┐
│ [🗺️ Google Maps    ▼] │
│ [🌍 OpenStreetMap  ▼] │
└────────────────────────┘
```

---

## 🧪 **Testing Scenarios**

### **Test Case 1: Tariff Independence**

```
1. Create Tariff "Standard Rate" (no vehicle/zone)
2. Link to Zone A
3. Link same tariff to Zone B
4. Update tariff pricing
5. Verify both zones show updated pricing
✅ PASS: Tariff is truly independent
```

### **Test Case 2: Zone Detection**

```
1. Create Zone "Downtown" (polygon)
2. Link Tariff "Peak Rate" to zone
3. Create job with pickup inside zone
4. Verify "Peak Rate" is offered
5. Create job with pickup outside zone
6. Verify all tariffs are shown
✅ PASS: Zone detection works correctly
```

### **Test Case 3: Vehicle-Zone Assignment**

```
1. Create Vehicle V1
2. Assign to Zone A, B, C
3. Create job in Zone D
4. Verify V1 not offered
5. Create job in Zone A
6. Verify V1 is offered
✅ PASS: Vehicle-zone filtering works
```

### **Test Case 4: Map Provider Toggle**

```
1. Set provider to Google Maps
2. Enter API key
3. Test API key (should validate)
4. Create job
5. Verify Google Maps autocomplete works
6. Toggle to OpenStreetMap
7. Verify OSM autocomplete works
✅ PASS: Map provider switching works
```

---

## 🚨 **Potential Issues & Solutions**

### **Issue 1: Existing Data**

**Problem:** Old zones have `tariffId`, new system doesn't
**Solution:** Migration script creates ZoneTariff records

### **Issue 2: Performance**

**Problem:** Zone detection requires point-in-polygon checks
**Solution:** Use PostGIS for efficient spatial queries

### **Issue 3: API Key Security**

**Problem:** Plain text storage is vulnerable
**Solution:** AES-256-GCM encryption with secure key management

### **Issue 4: Race Conditions**

**Problem:** Multiple tariffs, which one to use?
**Solution:** Priority + isDefault flags

---

## 📈 **Rollout Plan**

### **Week 1: Development**

- Day 1-2: Database schema + migration
- Day 3-4: Backend APIs
- Day 5: Testing

### **Week 2: UI Development**

- Day 1-2: Owner Panel updates
- Day 3-4: Dispatch Panel updates
- Day 5: E2E testing

### **Week 3: Staging & QA**

- Deploy to staging
- Full regression testing
- Performance testing
- Security audit

### **Week 4: Production**

- Deploy to production
- Monitor for issues
- Gather feedback
- Iterate

---

## 📞 **Support Checklist**

Before going live, ensure:

- [ ] Documentation updated
- [ ] User guide created
- [ ] Video tutorial recorded
- [ ] Support team trained
- [ ] Rollback plan ready
- [ ] Monitoring alerts configured

---

## ✅ **Pre-Implementation Checklist**

Before starting implementation:

- [ ] Backup database
- [ ] Review schema changes with team
- [ ] Estimate downtime (if any)
- [ ] Prepare communication to users
- [ ] Set up feature flag for gradual rollout
- [ ] Create rollback script
- [ ] Schedule implementation time

---

## 🎉 **Success Criteria**

Implementation is successful when:

- ✅ All tests pass
- ✅ No data loss during migration
- ✅ Performance metrics maintained
- ✅ User feedback positive
- ✅ Zero critical bugs in first week
- ✅ Documentation complete

---

**Ready to proceed?** 🚀

Start with Phase 1: Database Schema updates
