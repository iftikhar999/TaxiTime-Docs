# Multi-Driver Vehicle Assignment Implementation Plan

## Current Issue

The current schema only allows one driver per vehicle (`driverId` field in Vehicle model), but the business requirement is to allow **multiple drivers to be assigned to the same vehicle**.

## Proposed Solution

### Database Schema Changes

#### 1. Remove Single Driver Field from Vehicle

```prisma
model Vehicle {
  // Remove this line:
  // driverId String?

  // Keep everything else and add:
  assignedDrivers VehicleDriver[]
}
```

#### 2. Create VehicleDriver Junction Table

```prisma
model VehicleDriver {
  id          String   @id @default(cuid())
  createdAt   DateTime @default(now())
  updatedAt   DateTime @updatedAt

  // Relations
  vehicleId   String
  driverId    String
  vehicle     Vehicle  @relation(fields: [vehicleId], references: [id], onDelete: Cascade)
  driver      User     @relation(fields: [driverId], references: [id], onDelete: Cascade)

  // Assignment details
  isPrimary   Boolean  @default(false)  // One primary driver per vehicle
  assignedAt  DateTime @default(now())
  assignedBy  String?  // Owner who assigned
  notes       String?  // Assignment notes

  // Ensure unique driver-vehicle pairs
  @@unique([vehicleId, driverId])
  @@index([vehicleId])
  @@index([driverId])
  @@map("vehicle_drivers")
}
```

#### 3. Add Engaged Status Tracking

```prisma
model Vehicle {
  // ... existing fields

  // Track which driver is currently using the vehicle
  engagedDriverId String?
  engagedSince    DateTime?

  assignedDrivers VehicleDriver[]
}
```

---

## Migration Steps

### Step 1: Create Prisma Migration

```bash
cd /Applications/A_B_TAXI/backend

# Create migration file
npx prisma migrate dev --name add_multi_driver_vehicle_assignment --create-only
```

### Step 2: Data Migration Script

Create `migrate-vehicle-assignments.js` to migrate existing data:

```javascript
const { PrismaClient } = require("@prisma/client");
const prisma = new PrismaClient();

async function migrateVehicleAssignments() {
  console.log("🔄 Migrating single driver assignments to multi-driver...");

  // Get all vehicles with assigned drivers
  const vehicles = await prisma.vehicle.findMany({
    where: { driverId: { not: null } },
    select: { id: true, driverId: true, companyId: true },
  });

  console.log(`Found ${vehicles.length} vehicles with assigned drivers`);

  // Create VehicleDriver records
  for (const vehicle of vehicles) {
    await prisma.vehicleDriver.create({
      data: {
        vehicleId: vehicle.id,
        driverId: vehicle.driverId,
        isPrimary: true,
        assignedAt: new Date(),
        notes: "Migrated from single driver assignment",
      },
    });
  }

  console.log("✅ Migration complete!");
}

migrateVehicleAssignments()
  .catch(console.error)
  .finally(() => prisma.$disconnect());
```

### Step 3: Apply Migration

```bash
# Run the migration
npx prisma migrate deploy

# Migrate existing data
node migrate-vehicle-assignments.js

# Generate Prisma Client
npx prisma generate
```

---

## Backend API Changes

### Update Vehicle Response Mapper

```javascript
// routes/owner-vehicles.js

const mapVehicle = (vehicle, extras = {}) => ({
  id: vehicle.id,
  make: vehicle.make,
  model: vehicle.model,
  // ... other fields

  // NEW: Return array of assigned drivers
  assignedDrivers:
    vehicle.assignedDrivers?.map((ad) => ({
      driverId: ad.driverId,
      driverName: ad.driver?.firstName + " " + ad.driver?.lastName,
      isPrimary: ad.isPrimary,
      assignedAt: ad.assignedAt,
    })) || [],

  // NEW: Return current engaged driver
  engagedDriver: vehicle.engagedDriverId
    ? {
        id: vehicle.engagedDriverId,
        since: vehicle.engagedSince,
      }
    : null,

  // DEPRECATED: Keep for backward compatibility
  driverId: vehicle.assignedDrivers?.[0]?.driverId || null,
  driver: vehicle.assignedDrivers?.[0]?.driver
    ? {
        name: [
          vehicle.assignedDrivers[0].driver.firstName,
          vehicle.assignedDrivers[0].driver.lastName,
        ].join(" "),
        userId: vehicle.assignedDrivers[0].driverId,
      }
    : null,

  ...extras,
});
```

### Update GET /api/owner/vehicles

```javascript
router.get("/", async (req, res) => {
  const vehicles = await prisma.vehicle.findMany({
    where: { companyId: req.companyId },
    include: {
      assignedDrivers: {
        include: {
          driver: {
            select: {
              id: true,
              firstName: true,
              lastName: true,
              email: true,
              phone: true,
            },
          },
        },
        orderBy: { isPrimary: "desc" }, // Primary driver first
      },
    },
  });

  res.json({ vehicles: vehicles.map(mapVehicle) });
});
```

### Update POST /api/owner/vehicles

```javascript
router.post("/", async (req, res) => {
  const { driverIds, ...vehicleData } = req.body; // Accept array of driver IDs

  const vehicle = await prisma.vehicle.create({
    data: {
      ...vehicleData,
      companyId: req.companyId,
      // Create assignments
      assignedDrivers: driverIds?.length
        ? {
            create: driverIds.map((driverId, index) => ({
              driverId,
              isPrimary: index === 0, // First driver is primary
              assignedBy: req.user.id,
            })),
          }
        : undefined,
    },
    include: {
      assignedDrivers: {
        include: { driver: true },
      },
    },
  });

  res.status(201).json(mapVehicle(vehicle));
});
```

### Update PUT /api/owner/vehicles/:id

```javascript
router.put("/:id", async (req, res) => {
  const { driverIds, ...vehicleData } = req.body;

  await prisma.$transaction(async (tx) => {
    // Update vehicle
    await tx.vehicle.update({
      where: { id: req.params.id },
      data: vehicleData,
    });

    // Update driver assignments
    if (driverIds !== undefined) {
      // Remove all existing assignments
      await tx.vehicleDriver.deleteMany({
        where: { vehicleId: req.params.id },
      });

      // Create new assignments
      if (driverIds.length > 0) {
        await tx.vehicleDriver.createMany({
          data: driverIds.map((driverId, index) => ({
            vehicleId: req.params.id,
            driverId,
            isPrimary: index === 0,
            assignedBy: req.user.id,
          })),
        });
      }
    }
  });

  const updated = await prisma.vehicle.findUnique({
    where: { id: req.params.id },
    include: {
      assignedDrivers: { include: { driver: true } },
    },
  });

  res.json(mapVehicle(updated));
});
```

### New Endpoint: Assign/Unassign Drivers

```javascript
// POST /api/owner/vehicles/:id/assign-drivers
router.post("/:id/assign-drivers", async (req, res) => {
  const { driverIds, setPrimary } = req.body;

  // Add new driver assignments
  const assignments = await prisma.vehicleDriver.createMany({
    data: driverIds.map((driverId) => ({
      vehicleId: req.params.id,
      driverId,
      isPrimary: false,
      assignedBy: req.user.id,
    })),
    skipDuplicates: true,
  });

  // Set primary driver if specified
  if (setPrimary) {
    await prisma.vehicleDriver.updateMany({
      where: { vehicleId: req.params.id },
      data: { isPrimary: false },
    });

    await prisma.vehicleDriver.update({
      where: {
        vehicleId_driverId: {
          vehicleId: req.params.id,
          driverId: setPrimary,
        },
      },
      data: { isPrimary: true },
    });
  }

  res.json({
    message: "Drivers assigned successfully",
    count: assignments.count,
  });
});

// DELETE /api/owner/vehicles/:id/drivers/:driverId
router.delete("/:id/drivers/:driverId", async (req, res) => {
  await prisma.vehicleDriver.delete({
    where: {
      vehicleId_driverId: {
        vehicleId: req.params.id,
        driverId: req.params.driverId,
      },
    },
  });

  res.json({ message: "Driver unassigned successfully" });
});
```

---

## Frontend Changes

### Update Fleet Form State

```javascript
const [vehicleForm, setVehicleForm] = useState({
  // ... existing fields
  driverIds: [], // Changed from driverId to driverIds (array)
  primaryDriverId: null, // Track which driver is primary
});
```

### Update openEditModal

```javascript
const openEditModal = (vehicle) => {
  setSelectedVehicle(vehicle);
  setVehicleForm({
    // ... existing fields
    driverIds: vehicle.assignedDrivers?.map((ad) => ad.driverId) || [],
    primaryDriverId:
      vehicle.assignedDrivers?.find((ad) => ad.isPrimary)?.driverId || null,
  });
  setShowEditModal(true);
};
```

### Update Driver Assignment UI (Multi-Select)

```javascript
// Replace single select with multi-select
<div>
  <label className="block text-sm font-medium text-gray-700 mb-2">
    Assign Drivers (Multiple Selection)
  </label>
  <div className="space-y-2 max-h-48 overflow-y-auto border rounded-lg p-3">
    {drivers
      .filter((d) => d.isActive)
      .map((driver) => (
        <label
          key={driver.userId}
          className="flex items-center space-x-3 cursor-pointer hover:bg-gray-50 p-2 rounded"
        >
          <input
            type="checkbox"
            checked={vehicleForm.driverIds.includes(driver.userId)}
            onChange={(e) => {
              if (e.target.checked) {
                setVehicleForm({
                  ...vehicleForm,
                  driverIds: [...vehicleForm.driverIds, driver.userId],
                });
              } else {
                setVehicleForm({
                  ...vehicleForm,
                  driverIds: vehicleForm.driverIds.filter(
                    (id) => id !== driver.userId
                  ),
                  primaryDriverId:
                    vehicleForm.primaryDriverId === driver.userId
                      ? null
                      : vehicleForm.primaryDriverId,
                });
              }
            }}
            className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
          />
          <div className="flex-1">
            <span className="text-sm font-medium text-gray-900">
              {driver.name}
            </span>
            <span className="text-xs text-gray-500 ml-2">{driver.phone}</span>
          </div>
          {vehicleForm.driverIds.includes(driver.userId) && (
            <button
              type="button"
              onClick={() =>
                setVehicleForm({
                  ...vehicleForm,
                  primaryDriverId: driver.userId,
                })
              }
              className={`text-xs px-2 py-1 rounded ${
                vehicleForm.primaryDriverId === driver.userId
                  ? "bg-blue-600 text-white"
                  : "bg-gray-200 text-gray-600 hover:bg-gray-300"
              }`}
            >
              {vehicleForm.primaryDriverId === driver.userId
                ? "Primary"
                : "Set Primary"}
            </button>
          )}
        </label>
      ))}
  </div>
  <p className="text-xs text-gray-500 mt-2">
    Select multiple drivers. Click "Set Primary" to designate the main driver.
  </p>
</div>
```

### Update Vehicle Table Display

```javascript
<td className="px-6 py-4 text-sm text-gray-900">
  {vehicle.assignedDrivers?.length > 0 ? (
    <div className="space-y-1">
      {vehicle.assignedDrivers.slice(0, 2).map((ad, idx) => (
        <div key={idx} className="flex items-center space-x-1">
          <span>{ad.driverName}</span>
          {ad.isPrimary && (
            <span className="text-xs bg-blue-100 text-blue-800 px-2 py-0.5 rounded">
              Primary
            </span>
          )}
        </div>
      ))}
      {vehicle.assignedDrivers.length > 2 && (
        <span className="text-xs text-gray-500">
          +{vehicle.assignedDrivers.length - 2} more
        </span>
      )}
    </div>
  ) : (
    <span className="text-gray-400">Unassigned</span>
  )}
</td>
```

---

## Driver App Changes

### Update Vehicle Selection Screen

The driver app needs to check if the driver is assigned to the vehicle:

```javascript
// Check if driver can use this vehicle
const canUseVehicle = async (vehicleId, driverId) => {
  const assignment = await prisma.vehicleDriver.findUnique({
    where: {
      vehicleId_driverId: { vehicleId, driverId },
    },
  });

  return assignment !== null;
};

// When driver starts shift, mark vehicle as engaged
const startShift = async (vehicleId, driverId) => {
  await prisma.vehicle.update({
    where: { id: vehicleId },
    data: {
      engagedDriverId: driverId,
      engagedSince: new Date(),
    },
  });
};

// When driver ends shift, clear engaged status
const endShift = async (vehicleId) => {
  await prisma.vehicle.update({
    where: { id: vehicleId },
    data: {
      engagedDriverId: null,
      engagedSince: null,
    },
  });
};
```

---

## Testing Checklist

- [ ] Run migration successfully
- [ ] Existing vehicle assignments migrated correctly
- [ ] Can assign multiple drivers to single vehicle
- [ ] Can set primary driver
- [ ] Can remove driver from vehicle
- [ ] Vehicle list shows all assigned drivers
- [ ] Edit modal shows assigned drivers with checkboxes
- [ ] Driver app shows only assigned vehicles
- [ ] Engaged status tracks active driver correctly
- [ ] Backward compatibility maintained (API still returns first driver as "driverId")

---

## Rollback Plan

If issues occur, rollback with:

```bash
npx prisma migrate resolve --rolled-back add_multi_driver_vehicle_assignment
```

Then restore the old `driverId` field manually.

---

**Status**: ⏳ READY TO IMPLEMENT  
**Estimated Time**: 2-3 hours  
**Risk Level**: Medium (requires database migration)
