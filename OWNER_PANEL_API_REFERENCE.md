# Owner Panel API Reference

## Complete API Mapping & Data Shapes

---

## 🔐 Authentication

### Login

```javascript
POST /api/auth/login
Request: {
  email: string,
  password: string
}
Response: {
  message: string,
  token: string,
  user: {
    id: string,
    firstName: string,
    lastName: string,
    email: string,
    phone: string,
    role: string,
    isActive: boolean,
    isVerified: boolean,
    company: Company | null
  }
}
```

### Get Profile

```javascript
GET /api/auth/profile
Headers: { Authorization: "Bearer <token>" }
Response: {
  user: {
    id: string,
    firstName: string,
    lastName: string,
    email: string,
    phone: string,
    role: string,
    companyId: string | null,
    company: Company | null
  }
}
```

### Change Password

```javascript
PUT /api/auth/change-password
Headers: { Authorization: "Bearer <token>" }
Request: {
  currentPassword: string,
  newPassword: string
}
Response: {
  message: string
}
```

---

## 🏢 Company Management

### Get Company Profile

```javascript
GET /api/owner/company
Headers: { Authorization: "Bearer <token>" }
Response: {
  id: string,
  brandName: string,
  legalName: string,
  registrationNumber: string,
  status: 'ACTIVE' | 'SUSPENDED' | 'TRIAL' | 'TERMINATED',
  isActive: boolean,
  primaryContactEmail: string,
  primaryContactPhone: string,
  billingCurrency: string,
  commissionRate: number,
  dispatchMode: 'AUTO' | 'MANUAL' | 'HYBRID',
  autoAssignRadiusKm: number,
  maxParallelOffers: number,
  // ... other fields
}
```

### Update Company Profile

```javascript
PUT /api/owner/company
Headers: { Authorization: "Bearer <token>" }
Request: {
  brandName?: string,
  legalName?: string,
  primaryContactEmail?: string,
  primaryContactPhone?: string,
  dispatchMode?: string,
  autoAssignRadiusKm?: number,
  // ... other updatable fields
}
Response: {
  message: string,
  company: Company
}
```

---

## 📊 Analytics & Dashboard

### Get Dashboard Data

```javascript
GET /api/owner/analytics/dashboard?period=7d
Headers: { Authorization: "Bearer <token>" }
Query: {
  period: '7d' | '30d' | '90d'
}
Response: {
  kpis: {
    totalRides: number,
    completedRides: number,
    cancelledRides: number,
    totalRevenue: number,
    acceptanceRate: number,
    onTimePercentage: number,
    averageWaitTime: number,
    driverUtilization: number
  },
  trends: {
    ridesTimeSeries: Array<{
      date: string,
      completed: number,
      cancelled: number
    }>,
    revenueTimeSeries: Array<{
      date: string,
      revenue: number
    }>,
    hourlyDistribution: Array<{
      hour: number,
      rides: number
    }>
  },
  revenueTrend?: 'up' | 'down' | null,
  revenueTrendValue?: string,
  ridesTrend?: 'up' | 'down' | null,
  ridesTrendValue?: string
}
```

### Get KPIs

```javascript
GET /api/owner/analytics/kpis?period=30d
Headers: { Authorization: "Bearer <token>" }
Query: {
  period: '7d' | '30d' | '90d'
}
Response: {
  totalRides: number,
  completedRides: number,
  cancelledRides: number,
  totalRevenue: number,
  avgRideValue: number,
  activeDrivers: number,
  onlineDrivers: number,
  activeVehicles: number,
  // ... more KPIs
}
```

---

## 🚗 Fleet Management

### Get Vehicles

```javascript
GET /api/owner/vehicles?page=1&limit=20&search=&status=&vehicleType=
Headers: { Authorization: "Bearer <token>" }
Query: {
  page?: number (default: 1),
  limit?: number (default: 20),
  search?: string (searches make, model, licensePlate),
  status?: 'ACTIVE' | 'INACTIVE' | 'MAINTENANCE',
  vehicleType?: 'SEDAN' | 'SUV' | 'HATCHBACK' | 'VAN' | 'LUXURY' | 'ELECTRIC'
}
Response: {
  vehicles: Array<{
    id: string,
    make: string,
    model: string,
    year: number,
    color: string,
    licensePlate: string,
    vehicleType: VehicleType,
    capacity: number,
    fuelType: string,
    transmission: string,
    status: string,
    isActive: boolean,
    isAvailable: boolean,
    driverId: string | null,
    companyId: string,
    registrationNumber: string | null,
    registrationExpiry: DateTime | null,
    insuranceExpiry: DateTime | null,
    inspectionExpiry: DateTime | null,
    features: any[] | null
  }>,
  pagination: {
    currentPage: number,
    totalPages: number,
    totalCount: number,
    hasNextPage: boolean,
    hasPrevPage: boolean
  }
}
```

### Get Single Vehicle

```javascript
GET /api/owner/vehicles/:id
Headers: { Authorization: "Bearer <token>" }
Response: {
  id: string,
  make: string,
  model: string,
  // ... all vehicle fields
  driver?: {
    id: string,
    firstName: string,
    lastName: string,
    phone: string,
    email: string
  } | null
}
```

### Create Vehicle

```javascript
POST /api/owner/vehicles
Headers: { Authorization: "Bearer <token>" }
Request: {
  make: string (required),
  model: string (required),
  year: number (required),
  color: string,
  licensePlate: string (required, unique per company),
  registrationNumber?: string,
  vehicleType: VehicleType (required),
  capacity?: number (default: 4),
  fuelType?: string,
  transmission?: string,
  features?: any[],
  registrationExpiry?: ISO8601 date string,
  insuranceExpiry?: ISO8601 date string,
  inspectionExpiry?: ISO8601 date string,
  status?: 'ACTIVE' | 'INACTIVE' | 'MAINTENANCE'
}
Response: {
  message: string,
  vehicle: Vehicle
}
```

### Update Vehicle

```javascript
PUT /api/owner/vehicles/:id
Headers: { Authorization: "Bearer <token>" }
Request: {
  // Any updatable fields from create
}
Response: {
  message: string,
  vehicle: Vehicle
}
```

### Delete Vehicle

```javascript
DELETE /api/owner/vehicles/:id
Headers: { Authorization: "Bearer <token>" }
Response: {
  message: string
}
```

---

## 👨‍✈️ Driver Management

### Get Drivers

```javascript
GET /api/owner/drivers?page=1&limit=10&status=&search=
Headers: { Authorization: "Bearer <token>" }
Query: {
  page?: number (default: 1),
  limit?: number (default: 10),
  status?: 'ACTIVE' | 'INACTIVE' | 'SUSPENDED' | 'PENDING',
  search?: string (searches name, email, phone, licenseNumber)
}
Response: {
  drivers: Array<{
    id: string (CompanyDriver ID),
    userId: string (User ID),
    name: string,
    firstName: string,
    lastName: string,
    email: string,
    phone: string,
    status: string,
    employmentType: string,
    hireDate: DateTime,
    licenseNumber: string,
    licenseExpiry: DateTime,
    emergencyContact: string | null,
    emergencyPhone: string | null,
    isActive: boolean,
    isVerified: boolean,
    totalRides?: number,
    totalEarnings?: number,
    rating?: number
  }>,
  pagination: {
    page: number,
    limit: number,
    total: number,
    pages: number
  }
}
```

### Get Single Driver

```javascript
GET /api/owner/drivers/:id
Headers: { Authorization: "Bearer <token>" }
Response: {
  id: string,
  userId: string,
  name: string,
  // ... all driver fields
  stats: {
    completedRides: number,
    cancelledRides: number,
    totalEarnings: number,
    averageRating: number | null,
    lastRide: {
      id: string,
      status: string,
      completedAt: DateTime,
      actualFare: number
    } | null
  }
}
```

### Create Driver

```javascript
POST /api/owner/drivers
Headers: { Authorization: "Bearer <token>" }
Request: {
  firstName: string (required),
  lastName: string (required),
  email: string (required, unique),
  phone: string (required),
  password: string (required, min 6 chars),
  licenseNumber: string (required),
  licenseExpiry?: ISO8601 date string,
  employmentType?: 'FULL_TIME' | 'PART_TIME' | 'CONTRACT',
  hireDate?: ISO8601 date string,
  contractExpiry?: ISO8601 date string,
  status?: 'ACTIVE' | 'INACTIVE' | 'PENDING',
  emergencyContact?: string,
  emergencyPhone?: string,
  address?: string,
  city?: string
}
Response: {
  message: string,
  driver: {
    id: string,
    userId: string,
    // ... driver fields
  }
}
```

### Update Driver

```javascript
PUT /api/owner/drivers/:id
Headers: { Authorization: "Bearer <token>" }
Request: {
  // Any updatable fields from create
}
Response: {
  message: string,
  driver: Driver
}
```

### Update Driver Status

```javascript
PATCH /api/owner/drivers/:id/status
Headers: { Authorization: "Bearer <token>" }
Request: {
  status: 'ACTIVE' | 'INACTIVE' | 'SUSPENDED' | 'PENDING'
}
Response: {
  message: string,
  driver: Driver
}
```

### Delete Driver

```javascript
DELETE /api/owner/drivers/:id
Headers: { Authorization: "Bearer <token>" }
Response: {
  message: string
}
```

---

## 🗺️ Zones Management

### Get Zones

```javascript
GET /api/owner/zones
Headers: { Authorization: "Bearer <token>" }
Response: {
  zones: Array<{
    id: string,
    name: string,
    type: string,
    boundaries: any, // GeoJSON
    isActive: boolean,
    surgeMultiplier: number,
    // ... other zone fields
  }>
}
```

### Create Zone

```javascript
POST /api/owner/zones
Headers: { Authorization: "Bearer <token>" }
Request: {
  name: string,
  type: string,
  boundaries: any, // GeoJSON
  // ... other zone fields
}
Response: {
  message: string,
  zone: Zone
}
```

---

## 💰 Tariffs Management

### Get Tariffs

```javascript
GET /api/owner/tariffs
Headers: { Authorization: "Bearer <token>" }
Response: {
  tariffs: Array<{
    id: string,
    name: string,
    vehicleType: VehicleType,
    baseFare: number,
    perKmRate: number,
    perMinuteRate: number,
    minimumFare: number,
    // ... other tariff fields
  }>
}
```

### Create Tariff

```javascript
POST /api/owner/tariffs
Headers: { Authorization: "Bearer <token>" }
Request: {
  name: string,
  vehicleType: VehicleType,
  baseFare: number,
  perKmRate: number,
  perMinuteRate: number,
  minimumFare: number,
  // ... other tariff fields
}
Response: {
  message: string,
  tariff: Tariff
}
```

---

## ⚙️ Settings

### Get Company Settings

```javascript
GET / api / owner / settings;
Headers: {
  Authorization: "Bearer <token>";
}
Response: {
  // Company settings
}
```

### Update Company Settings

```javascript
PUT /api/owner/settings
Headers: { Authorization: "Bearer <token>" }
Request: {
  // Settings to update
}
Response: {
  message: string,
  settings: Settings
}
```

### Get Operational Settings

```javascript
GET / api / owner / settings / operational;
Headers: {
  Authorization: "Bearer <token>";
}
Response: {
  // Operational settings
}
```

### Update Operational Settings

```javascript
PUT /api/owner/settings/operational
Headers: { Authorization: "Bearer <token>" }
Request: {
  // Operational settings to update
}
Response: {
  message: string,
  settings: Settings
}
```

### Get Notification Settings

```javascript
GET / api / owner / settings / notifications;
Headers: {
  Authorization: "Bearer <token>";
}
Response: {
  // Notification preferences
}
```

### Update Notification Settings

```javascript
PUT /api/owner/settings/notifications
Headers: { Authorization: "Bearer <token>" }
Request: {
  // Notification preferences
}
Response: {
  message: string,
  settings: Settings
}
```

---

## 📄 Enums & Constants

### VehicleType

```
SEDAN | SUV | HATCHBACK | VAN | LUXURY | ELECTRIC
```

### Vehicle Status

```
ACTIVE | INACTIVE | MAINTENANCE
```

### Driver Status

```
ACTIVE | INACTIVE | SUSPENDED | PENDING
```

### Employment Type

```
FULL_TIME | PART_TIME | CONTRACT
```

### Company Status

```
ACTIVE | SUSPENDED | TRIAL | TERMINATED
```

### Dispatch Mode

```
AUTO | MANUAL | HYBRID
```

---

## 🔄 Data Flow Examples

### Creating a Vehicle with Driver Assignment

```javascript
// 1. Get list of available drivers
const driversResponse = await driversAPI.getDrivers({ status: "ACTIVE" });
const drivers = driversResponse.drivers;

// 2. Create vehicle
const vehicleData = {
  make: "Toyota",
  model: "Camry",
  year: 2023,
  color: "Silver",
  licensePlate: "ABC123",
  vehicleType: "SEDAN",
  capacity: 4,
  transmission: "automatic",
  fuelType: "gasoline",
};

const createResponse = await fleetAPI.createVehicle(vehicleData);

// 3. If driver assignment needed, update vehicle
if (selectedDriverUserId) {
  await fleetAPI.updateVehicle(createResponse.vehicle.id, {
    driverId: selectedDriverUserId,
  });
}
```

### Filtering Dashboard by Period

```javascript
// User selects period
const [period, setPeriod] = useState("7d");

// Load dashboard with period
useEffect(() => {
  const loadDashboard = async () => {
    const data = await ownerAPI.getDashboard(period);
    // data.kpis contains KPI values
    // data.trends contains time series
  };
  loadDashboard();
}, [period]);
```

---

## ⚠️ Error Handling

All endpoints may return these error responses:

### 400 Bad Request

```javascript
{
  error: string,
  message: string,
  errors?: Array<{ field: string, message: string }>
}
```

### 401 Unauthorized

```javascript
{
  message: "Unauthorized" | "Invalid token" | "Token expired";
}
```

### 403 Forbidden

```javascript
{
  error: string,
  message: 'Insufficient permissions' | 'Access denied'
}
```

### 404 Not Found

```javascript
{
  error: string,
  message: 'Resource not found'
}
```

### 500 Internal Server Error

```javascript
{
  message: "Internal server error";
}
```

---

## 🎯 Frontend Usage Patterns

### Using Auth Context

```javascript
import { useAuth } from "../contexts/AuthContext";

const MyComponent = () => {
  const { user, token, isAuthenticated, login, logout } = useAuth();

  // user.companyId available for company-specific calls
  // token automatically added to all API calls via interceptor
};
```

### API Call Pattern

```javascript
try {
  setLoading(true);
  const response = await someAPI.getData();
  setData(response.items || response.data || []);
  toast.success("Data loaded successfully");
} catch (error) {
  const message = error.response?.data?.message || "Failed to load data";
  toast.error(message);
  console.error("API Error:", error);
} finally {
  setLoading(false);
}
```

---

## 📚 Additional Resources

- Backend Routes: `/Applications/A_B_TAXI/backend/routes/`
- Prisma Schema: `/Applications/A_B_TAXI/backend/prisma/schema.prisma`
- Frontend Services: `/Applications/A_B_TAXI/frontend/owner-panel/src/services/api.js`
