# SEED DATA REVIEW - MISSING COMPONENTS

## 📋 Current Seed Status

### ✅ **What's Already Included:**

1. **Master Data:**

   - ✅ Countries (6)
   - ✅ Currencies (7)
   - ✅ Vehicle Types (15)
   - ✅ Service Cities (3)
   - ✅ Fare Types (5)
   - ✅ Document Types (5)

2. **Business Plans:**

   - ✅ Subscription Plans (7)

3. **Core Users & Companies:**

   - ✅ Super Admin (1)
   - ✅ Company Owners (3)
   - ✅ Companies (3)
   - ✅ Drivers (12)
   - ✅ Company-Driver Relations (12)

4. **Operational Data:**
   - ✅ Company Zones (6)
   - ✅ Company Tariffs (17)
   - ✅ Company Vehicles (24)
   - ✅ Pricing Templates (3)

---

## ❌ **What's MISSING (Recommendations to Add):**

### 1. **Global Configuration** ⭐ HIGH PRIORITY

**Purpose:** System-wide settings that control platform behavior

**Should Include:**

```javascript
GlobalConfiguration entries for:
- Vehicle Type Mapping (maps codes to display names)
- Payment Methods (Credit Card, Cash, Wallet, etc.)
- Notification Settings (Email, SMS, Push templates)
- Operational Settings (max wait time, auto-assign timeout)
- Feature Flags (enable/disable features globally)
- API Rate Limits
- Currency Exchange Rates
- Time Zone Settings
- Language Translations
```

**Why Important:**

- Controls system behavior without code changes
- Allows dynamic feature toggling
- Manages payment integrations
- Controls notification templates

---

### 2. **Company Configuration** ⭐ MEDIUM PRIORITY

**Purpose:** Company-specific overrides of global settings

**Should Include:**

```javascript
CompanyConfiguration for each company:
- Custom branding (colors, logo URLs)
- Custom commission rates
- Auto-assign settings (radius, timeout)
- Working hours
- Holiday calendar
- Notification preferences
- Custom payment methods enabled
```

**Why Important:**

- Each company can customize their operations
- Overrides global defaults
- Enables white-label functionality

---

### 3. **Sample Passengers** ⭐ MEDIUM PRIORITY

**Purpose:** Test passenger accounts for realistic testing

**Should Include:**

```javascript
5-10 Passenger users:
- passenger1@gmail.com
- passenger2@gmail.com
- With complete profiles (address, preferences)
- With wallet balances for testing
- Across different cities
```

**Why Important:**

- Needed for end-to-end ride testing
- Wallet/payment flow testing
- Rating and feedback testing

---

### 4. **Sample Rides** ⭐ MEDIUM PRIORITY

**Purpose:** Historical ride data for analytics and reports

**Should Include:**

```javascript
20-30 completed rides:
- Various statuses (COMPLETED, CANCELLED)
- Different payment methods
- Different zones
- With ratings
- Across different time periods
```

**Why Important:**

- Tests analytics dashboards
- Tests reporting features
- Shows revenue calculations
- Tests driver performance metrics

---

### 5. **Sample Merchants (for Food Delivery)** ⭐ LOW PRIORITY

**Purpose:** If platform supports food delivery

**Should Include:**

```javascript
3-5 Merchants:
- Fast food restaurant
- Fine dining
- Grocery store
- With menus and operating hours
```

**Why Important:**

- Tests multi-service platform features
- Tests delivery order management
- Tests merchant commission calculations

---

### 6. **Payment Methods Master** ⭐ LOW PRIORITY

**Purpose:** Available payment options

**Should Include:**

```javascript
Payment methods:
- Cash
- Credit/Debit Card
- Wallet
- Apple Pay
- Google Pay
- Bank Transfer
```

**Why Important:**

- Standardizes payment options
- Controls which methods are available per country
- Manages payment gateway integrations

---

### 7. **Sample Jobs (Delivery Orders)** ⭐ LOW PRIORITY

**Purpose:** If platform supports delivery/courier services

**Should Include:**

```javascript
10-15 delivery jobs:
- PACKAGE_DELIVERY
- FOOD_DELIVERY
- GROCERY_DELIVERY
- Various statuses
```

**Why Important:**

- Tests multi-service platform
- Tests driver assignment logic
- Tests route optimization

---

### 8. **Sample Support Tickets** ⭐ LOW PRIORITY

**Purpose:** Customer support system testing

**Should Include:**

```javascript
5-10 support tickets:
- Open tickets
- Resolved tickets
- Different priorities
- Different categories
```

**Why Important:**

- Tests support workflow
- Tests ticket assignment
- Tests response time metrics

---

### 9. **Sample Notifications** ⭐ LOW PRIORITY

**Purpose:** Historical notification data

**Should Include:**

```javascript
Sample notifications:
- Ride confirmations
- Payment confirmations
- Promotions
- System alerts
```

**Why Important:**

- Tests notification center UI
- Tests notification preferences
- Tests read/unread states

---

### 10. **Driver Shifts** ⭐ LOW PRIORITY

**Purpose:** Driver availability scheduling

**Should Include:**

```javascript
Driver shifts:
- Current active shifts
- Scheduled future shifts
- Past shifts with earnings
```

**Why Important:**

- Tests shift management
- Tests driver availability
- Tests earnings calculations

---

## 🎯 **PRIORITY RECOMMENDATIONS:**

### **Phase 1: Essential for Core Testing** (Implement Now)

1. ✅ Master Data (DONE)
2. ✅ Subscription Plans (DONE)
3. ✅ Users & Companies (DONE)
4. ✅ Zones & Tariffs (DONE)
5. ✅ Vehicles & Drivers (DONE)
6. ⚠️ **Global Configuration** (MISSING - HIGH PRIORITY)
7. ⚠️ **Sample Passengers** (MISSING - NEEDED FOR TESTING)

### **Phase 2: Enhanced Testing** (Nice to Have)

8. ⚠️ Company Configuration
9. ⚠️ Sample Rides (for analytics)
10. ⚠️ Payment Methods Master

### **Phase 3: Future Enhancement** (Optional)

11. Sample Merchants
12. Sample Jobs
13. Support Tickets
14. Notifications
15. Driver Shifts

---

## 🔍 **DETAILED RECOMMENDATIONS:**

### **1. Add Global Configuration**

```javascript
// Add after Subscription Plans section

// ==========================================
// 0c. CREATE GLOBAL CONFIGURATION
// ==========================================
console.log("⚙️  Creating Global Configuration...");

const globalConfigs = await Promise.all([
  // Payment Methods
  prisma.globalConfiguration.create({
    data: {
      key: "paymentMethods",
      category: "business",
      displayName: "Available Payment Methods",
      description: "Supported payment methods across the platform",
      dataType: "json",
      value: {
        methods: [
          { code: "CASH", name: "Cash", icon: "💵", enabled: true },
          {
            code: "CARD",
            name: "Credit/Debit Card",
            icon: "💳",
            enabled: true,
          },
          { code: "WALLET", name: "Digital Wallet", icon: "👛", enabled: true },
          { code: "APPLE_PAY", name: "Apple Pay", icon: "🍎", enabled: false },
          { code: "GOOGLE_PAY", name: "Google Pay", icon: "G", enabled: false },
        ],
      },
      isActive: true,
    },
  }),

  // Auto-Assign Settings
  prisma.globalConfiguration.create({
    data: {
      key: "autoAssignSettings",
      category: "operational",
      displayName: "Auto-Assign Configuration",
      description: "Settings for automatic driver assignment",
      dataType: "json",
      value: {
        enabled: true,
        radiusKm: 5,
        maxOffers: 3,
        offerTimeoutSeconds: 30,
        escalationIntervalSeconds: 60,
        maxEscalations: 3,
      },
      isActive: true,
    },
  }),

  // Notification Templates
  prisma.globalConfiguration.create({
    data: {
      key: "notificationTemplates",
      category: "system",
      displayName: "Notification Templates",
      description: "Message templates for various notifications",
      dataType: "json",
      value: {
        rideConfirmed: "Your ride has been confirmed! Driver: {driverName}",
        rideStarted: "Your ride has started. Estimated arrival: {eta} minutes",
        rideCompleted: "Trip completed. Total: {currency}{amount}. Thank you!",
        driverAssigned: "Driver {driverName} is on the way. ETA: {eta} minutes",
      },
      isActive: true,
    },
  }),

  // Feature Flags
  prisma.globalConfiguration.create({
    data: {
      key: "featureFlags",
      category: "system",
      displayName: "Feature Flags",
      description: "Enable/disable platform features",
      dataType: "json",
      value: {
        rideSharing: true,
        foodDelivery: false,
        packageDelivery: false,
        scheduledRides: true,
        multiStop: true,
        driverRatings: true,
        passengerRatings: true,
        wallet: true,
        promotions: false,
      },
      isActive: true,
    },
  }),
]);

console.log(`   ✅ Created ${globalConfigs.length} global configurations\n`);
```

### **2. Add Sample Passengers**

```javascript
// Add after Drivers section

// ==========================================
// 6. CREATE SAMPLE PASSENGERS
// ==========================================
console.log("👥 Creating Sample Passengers...");

const passengers = [];
const passengerData = [
  {
    firstName: "John",
    lastName: "Doe",
    email: "john.doe@gmail.com",
    phone: "+15551234567",
    city: "New York",
  },
  {
    firstName: "Jane",
    lastName: "Smith",
    email: "jane.smith@gmail.com",
    phone: "+15551234568",
    city: "New York",
  },
  {
    firstName: "Bob",
    lastName: "Johnson",
    email: "bob.johnson@gmail.com",
    phone: "+15551234569",
    city: "Los Angeles",
  },
  {
    firstName: "Alice",
    lastName: "Williams",
    email: "alice.williams@gmail.com",
    phone: "+15551234570",
    city: "Los Angeles",
  },
  {
    firstName: "Charlie",
    lastName: "Brown",
    email: "charlie.brown@gmail.com",
    phone: "+15551234571",
    city: "Chicago",
  },
];

for (const data of passengerData) {
  const passenger = await prisma.user.create({
    data: {
      firstName: data.firstName,
      lastName: data.lastName,
      email: data.email,
      phone: data.phone,
      password: hashedPassword,
      role: "PASSENGER",
      isActive: true,
      isVerified: true,
      address: {
        street: "123 Main St",
        city: data.city,
        state:
          data.city === "New York"
            ? "NY"
            : data.city === "Los Angeles"
            ? "CA"
            : "IL",
        zipCode: "10001",
      },
      preferences: {
        language: "en",
        currency: "USD",
        notifications: { push: true, email: true },
      },
    },
  });
  passengers.push(passenger);
}

console.log(`   ✅ Created ${passengers.length} test passengers\n`);
```

---

## 📊 **Summary**

### **Current Status:**

- ✅ 90% Complete for basic testing
- ✅ All master data populated
- ✅ Business structure complete
- ✅ Operational data ready

### **Missing for Full Testing:**

- ⚠️ Global Configuration (system settings)
- ⚠️ Sample Passengers (end-to-end testing)
- ⚠️ Sample Rides (analytics/reporting)

### **Recommendation:**

**Add Global Configuration and Sample Passengers** to reach 95% completeness for production testing. The other items can be added based on specific testing needs.

**Estimated Time:** 30-45 minutes to implement recommended additions.

---

**Last Updated:** 8 October 2025
**Reviewer:** AI Assistant
**Status:** ⚠️ Recommendations Ready for Implementation
