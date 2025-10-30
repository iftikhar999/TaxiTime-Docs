# Tariff-Zone System API Reference

Complete API reference for the redesigned tariff-zone system.

---

## 🎯 Overview

**Base URL:** `http://localhost:3000/api`  
**Authentication:** Required (JWT Bearer token)  
**Content-Type:** `application/json`

---

## 📦 Tariff Management API

### List All Tariffs

```http
GET /api/owner/tariffs-v2
Authorization: Bearer <token>
```

**Response:**

```json
{
  "success": true,
  "data": [
    {
      "id": "tariff123",
      "name": "Standard Tariff",
      "baseFare": 5.0,
      "perKmRate": 1.5,
      "perMinuteRate": 0.25,
      "linkedZones": [
        {
          "zoneId": "zone1",
          "zoneName": "Downtown",
          "isDefault": true,
          "priority": 10
        }
      ],
      "zonesCount": 3,
      "ridesCount": 150
    }
  ]
}
```

---

### Create Tariff (No Vehicle Type!)

```http
POST /api/owner/tariffs-v2
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "Premium Tariff",
  "description": "Higher rates for premium service",
  "baseFare": 10.00,
  "perKmRate": 2.50,
  "perMinuteRate": 0.50,
  "minimumFare": 15.00,
  "waitingFee": 0.30,
  "airportFee": 5.00,
  "peakHourMultiplier": 1.5,
  "nightTimeMultiplier": 1.3,
  "zoneIds": ["zone1", "zone2"]  // Optional: link zones immediately
}
```

---

### Update Tariff

```http
PUT /api/owner/tariffs-v2/:id
Authorization: Bearer <token>
Content-Type: application/json

{
  "baseFare": 12.00,
  "perKmRate": 3.00
}
```

---

### Delete Tariff

```http
DELETE /api/owner/tariffs-v2/:id
Authorization: Bearer <token>
```

**Note:** Cannot delete if tariff is in use by active rides.

---

## 🗺️ Zone-Tariff Linking API

### Get Tariffs for Zone

```http
GET /api/owner/zones/:zoneId/tariffs
Authorization: Bearer <token>
```

**Response:**

```json
{
  "success": true,
  "data": [
    {
      "id": "tariff1",
      "name": "Standard",
      "linkId": "link123",
      "isDefault": true,
      "priority": 10,
      "activeFrom": null,
      "activeTo": null
    }
  ]
}
```

---

### Link Tariffs to Zone

```http
POST /api/owner/zones/:zoneId/tariffs
Authorization: Bearer <token>
Content-Type: application/json

{
  "tariffIds": ["tariff1", "tariff2", "tariff3"],
  "setAsDefault": true  // First tariff becomes default
}
```

---

### Set Default Tariff

```http
PUT /api/owner/zones/:zoneId/tariffs/:tariffId/default
Authorization: Bearer <token>
```

---

### Set Time-Based Rules

```http
PUT /api/owner/zones/:zoneId/tariffs/:tariffId/schedule
Authorization: Bearer <token>
Content-Type: application/json

{
  "activeFrom": "2025-01-01T00:00:00Z",
  "activeTo": "2025-12-31T23:59:59Z",
  "daysOfWeek": "1,2,3,4,5",  // Mon-Fri
  "timeFrom": "07:00",
  "timeTo": "19:00"
}
```

---

### Reorder Tariff Priorities

```http
PUT /api/owner/zones/:zoneId/tariffs/reorder
Authorization: Bearer <token>
Content-Type: application/json

{
  "orderedTariffIds": ["tariff3", "tariff1", "tariff2"]  // Highest to lowest priority
}
```

---

### Unlink Tariff from Zone

```http
DELETE /api/owner/zones/:zoneId/tariffs/:tariffId
Authorization: Bearer <token>
```

---

## 🚗 Vehicle-Zone Linking API

### Get Zones for Vehicle

```http
GET /api/owner/vehicles/:vehicleId/zones
Authorization: Bearer <token>
```

**Response:**

```json
{
  "success": true,
  "data": [
    {
      "id": "zone1",
      "name": "Downtown",
      "linkId": "link123",
      "isApproved": true,
      "canOperate": true,
      "validFrom": "2025-01-01T00:00:00Z",
      "validTo": null
    }
  ]
}
```

---

### Link Zones to Vehicle

```http
POST /api/owner/vehicles/:vehicleId/zones
Authorization: Bearer <token>
Content-Type: application/json

{
  "zoneIds": ["zone1", "zone2", "zone3"],
  "isApproved": true,
  "canOperate": true
}
```

---

### Bulk Assign Zones (Replace)

```http
POST /api/owner/vehicles/:vehicleId/zones/bulk
Authorization: Bearer <token>
Content-Type: application/json

{
  "zoneIds": ["zone1", "zone5", "zone7"],
  "replaceExisting": true,  // Remove all existing, add these
  "isApproved": true,
  "canOperate": true
}
```

---

### Update Zone Permissions

```http
PUT /api/owner/vehicles/:vehicleId/zones/:zoneId/permissions
Authorization: Bearer <token>
Content-Type: application/json

{
  "isApproved": true,
  "canOperate": false,
  "validFrom": "2025-02-01T00:00:00Z",
  "validTo": "2025-12-31T23:59:59Z"
}
```

---

### Get Available Zones

```http
GET /api/owner/vehicles/:vehicleId/zones/available
Authorization: Bearer <token>
```

Returns all zones NOT yet assigned to the vehicle.

---

### Unlink Zone from Vehicle

```http
DELETE /api/owner/vehicles/:vehicleId/zones/:zoneId
Authorization: Bearer <token>
```

---

## 🗺️ Map Settings API

### Get Map Settings

```http
GET /api/owner/map-settings
Authorization: Bearer <token>
```

**Response:**

```json
{
  "success": true,
  "data": {
    "id": "settings1",
    "companyId": "company1",
    "mapProvider": "OPENSTREETMAP",
    "hasGoogleMapsApiKey": false,
    "placeApiProvider": "OPENSTREETMAP",
    "defaultLanguage": "en",
    "defaultCurrency": "USD",
    "timezone": "UTC"
  }
}
```

---

### Update Map Settings

```http
PUT /api/owner/map-settings
Authorization: Bearer <token>
Content-Type: application/json

{
  "mapProvider": "GOOGLE_MAPS",
  "googleMapsApiKey": "AIzaSyC1234567890abcdef",
  "placeApiProvider": "GOOGLE_MAPS",
  "defaultLanguage": "en",
  "defaultCurrency": "USD",
  "timezone": "America/New_York"
}
```

---

### Quick Toggle Provider

```http
PUT /api/owner/map-settings/provider
Authorization: Bearer <token>
Content-Type: application/json

{
  "provider": "GOOGLE_MAPS"  // or "OPENSTREETMAP"
}
```

**Note:** Switching to Google Maps requires API key to be set first.

---

### Test API Key

```http
POST /api/owner/map-settings/test-api-key
Authorization: Bearer <token>
Content-Type: application/json

{
  "apiKey": "AIzaSyC1234567890abcdef"
}
```

**Response:**

```json
{
  "success": true,
  "message": "API key is valid",
  "data": {
    "valid": true,
    "provider": "Google Maps"
  }
}
```

---

### Get Decrypted API Key

```http
GET /api/owner/map-settings/api-key
Authorization: Bearer <token>
```

**Response:**

```json
{
  "success": true,
  "data": {
    "apiKey": "AIzaSyC1234567890abcdef",
    "provider": "GOOGLE_MAPS"
  }
}
```

⚠️ **Use with caution!** This endpoint returns the decrypted key.

---

### Remove API Key

```http
DELETE /api/owner/map-settings/api-key
Authorization: Bearer <token>
```

**Note:** Cannot remove key while using Google Maps. Switch to OpenStreetMap first.

---

## 📍 Dispatch Zone Detection API

### Detect Zone from Coordinates

```http
POST /api/dispatch/zones/detect
Authorization: Bearer <token>
Content-Type: application/json

{
  "lat": 40.7128,
  "lng": -74.0060
}
```

**Response:**

```json
{
  "success": true,
  "data": {
    "zone": {
      "id": "zone1",
      "name": "Manhattan",
      "description": "Downtown Manhattan area",
      "surgeMultiplier": 1.2
    },
    "defaultTariff": {
      "id": "tariff1",
      "name": "Standard",
      "baseFare": 5.0,
      "perKmRate": 1.5,
      "perMinuteRate": 0.25
    }
  }
}
```

---

### Get Tariffs for Zone

```http
GET /api/dispatch/zones/:zoneId/tariffs
Authorization: Bearer <token>
```

Returns all active tariffs linked to the zone.

---

### Get Active Tariff (Time-Aware)

```http
GET /api/dispatch/zones/:zoneId/tariff/active
Authorization: Bearer <token>
```

Returns the currently active tariff based on time rules.

---

## 💰 Fare Calculation API

### Calculate Fare (Manual)

```http
POST /api/dispatch/calculate-fare
Authorization: Bearer <token>
Content-Type: application/json

{
  "tariffId": "tariff123",
  "pickup": { "lat": 40.7128, "lng": -74.0060 },
  "dropoff": { "lat": 40.7580, "lng": -73.9855 },
  "zoneId": "zone1",  // Optional
  "distance": 5.2,    // Optional (km)
  "duration": 15,     // Optional (minutes)
  "waitingTime": 3,   // Optional (minutes)
  "isAirport": false,
  "tollFees": 2.50
}
```

**Response:**

```json
{
  "success": true,
  "data": {
    "baseFare": 5.0,
    "distance": 5.2,
    "distanceCharge": 7.8,
    "duration": 15.0,
    "durationCharge": 3.75,
    "waitingTime": 3,
    "waitingCharge": 0.9,
    "tollFees": 2.5,
    "timeMultiplier": 1.5,
    "zoneSurgeMultiplier": 1.2,
    "subtotal": 23.34,
    "total": 23.34,
    "currency": "USD",
    "tariffId": "tariff123",
    "tariffName": "Standard Tariff"
  }
}
```

---

### Estimate Fare (Auto-Detect)

```http
POST /api/dispatch/estimate-fare
Authorization: Bearer <token>
Content-Type: application/json

{
  "pickup": { "lat": 40.7128, "lng": -74.0060 },
  "dropoff": { "lat": 40.7580, "lng": -73.9855 }
}
```

**Response:** Same as Calculate Fare

**Features:**

- Auto-detects zone from pickup coordinates
- Selects time-appropriate tariff
- Calculates distance using Haversine formula
- Applies all multipliers

---

## 🔐 Authentication

All endpoints require a valid JWT token in the Authorization header:

```http
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Roles:**

- `OWNER` - Full access to all owner endpoints
- `COMPANY_ADMIN` - Same as owner
- `ADMIN` - System-wide access
- `DISPATCHER` - Dispatch panel endpoints only

---

## ❌ Error Responses

**401 Unauthorized:**

```json
{
  "success": false,
  "message": "No token provided"
}
```

**403 Forbidden:**

```json
{
  "success": false,
  "message": "Insufficient permissions"
}
```

**404 Not Found:**

```json
{
  "success": false,
  "message": "Tariff not found"
}
```

**400 Bad Request:**

```json
{
  "success": false,
  "message": "Invalid map provider. Must be GOOGLE_MAPS or OPENSTREETMAP"
}
```

**500 Internal Server Error:**

```json
{
  "success": false,
  "message": "Failed to calculate fare",
  "error": "Detailed error message"
}
```

---

## 🧪 Testing Examples

### Test Tariff Creation

```bash
curl -X POST http://localhost:3000/api/owner/tariffs-v2 \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test Tariff",
    "baseFare": 5.00,
    "perKmRate": 1.50,
    "perMinuteRate": 0.25,
    "minimumFare": 10.00
  }'
```

### Test Zone Detection

```bash
curl -X POST http://localhost:3000/api/dispatch/zones/detect \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "lat": 40.7128,
    "lng": -74.0060
  }'
```

### Test Fare Calculation

```bash
curl -X POST http://localhost:3000/api/dispatch/estimate-fare \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "pickup": {"lat": 40.7128, "lng": -74.0060},
    "dropoff": {"lat": 40.7580, "lng": -73.9855}
  }'
```

---

## 📚 Related Documentation

- [Phase 1 Complete](./PHASE_1_COMPLETE.md) - Database schema changes
- [Phase 2 Complete](./PHASE_2_COMPLETE.md) - Full API documentation
- [Tariff-Zone Redesign](./TARIFF_ZONE_REDESIGN.md) - System architecture
- [Implementation Guide](./TARIFF_ZONE_IMPLEMENTATION_GUIDE.md) - Step-by-step guide

---

**Last Updated:** January 2025  
**Version:** 2.0.0  
**Status:** ✅ Production Ready
