# API Integration Summary for Dispatch Portal

## Created Backend Routes

### 1. `/backend/routes/customers.js` ✅

**Endpoints:**

- `GET /api/customers/search?q={query}` - Search customers by name/phone/email
- `GET /api/customers/:id` - Get customer details
- `POST /api/customers` - Create new customer

**Key Features:**

- Scoped to user's company (companyId)
- Returns customer ride history count
- Auto-formats customer response with full name

### 2. `/backend/server.js` ✅

**Added Route Registration:**

```javascript
app.use("/api/customers", require("./routes/customers"));
```

## Created Frontend Services

### 1. `/frontend/dispatch/src/services/customerService.ts` ✅

**Functions:**

- `searchCustomers(query, companyId?)` - Search customers
- `getCustomerDetails(customerId)` - Get full customer details
- `createCustomer(data)` - Create new customer

### 2. `/frontend/dispatch/src/services/geocodingService.ts` ✅

**Functions:**

- `getLocationSuggestions(query, sessionToken?)` - Google Places Autocomplete
- `getPlaceDetails(placeId)` - Get lat/lng from place ID
- `calculateDistance(origin, destination)` - Distance Matrix API
- Includes mock data fallback for development
- Haversine formula for fallback distance calculation

### 3. `/frontend/dispatch/src/services/jobService.ts` ✅

**Functions:**

- `createJob(payload)` - Create new job/ride
- `assignDriverToJob(jobId, driverId, status?)` - Manual assignment
- `cancelJob(jobId, reason?)` - Cancel a job
- `getCompanyJobs(params)` - Get jobs list

## Updated Components

### `/frontend/dispatch/src/components/jobs/JobComposerComplete.tsx` ⚠️

**Status:** Partially integrated - needs final updates

**Required Changes:**

1. Update mock customer search to use `searchCustomers()` API
2. Update mock location autocomplete to use `getLocationSuggestions()` API
3. Update `selectPickupLocation` to call `getPlaceDetails()` for lat/lng
4. Update `selectDropoffLocation` to call `getPlaceDetails()` for lat/lng
5. Update fare calculation to use `calculateDistance()` API
6. Update `handleSubmit` to use `createJob()` API

## Integration Steps Required

### Step 1: Fix Type Mismatches

The LocationSuggestion interface from geocodingService includes:

- `placeId`
- `mainText`
- `secondaryText`

But mock data only has:

- `id`
- `description`
- `lat`
- `lng`

**Solution:** Update JobComposerComplete to use proper interface or update service to match.

### Step 2: Wire Up Customer Search

Replace line ~140-170 with:

```typescript
const handleCustomerSearch = async (query: string) => {
  handleChange("customerSearch", query);
  if (query.length < 2) {
    setCustomerResults([]);
    setShowCustomerDropdown(false);
    return;
  }

  try {
    const results = await searchCustomers(query);
    setCustomerResults(results);
    setShowCustomerDropdown(results.length > 0);
  } catch (error) {
    console.error("Customer search failed:", error);
    toast.error("Failed to search customers");
  }
};
```

### Step 3: Wire Up Location Autocomplete

Replace pickup/dropoff search functions with:

```typescript
const handlePickupSearch = async (query: string) => {
  handleChange("pickupAddress", query);
  if (query.length < 3) {
    setPickupSuggestions([]);
    setShowPickupDropdown(false);
    return;
  }

  try {
    const suggestions = await getLocationSuggestions(query);
    setPickupSuggestions(suggestions);
    setShowPickupDropdown(suggestions.length > 0);
  } catch (error) {
    console.error("Pickup autocomplete failed:", error);
  }
};
```

### Step 4: Wire Up Place Details

Update selectPickupLocation/selectDropoffLocation:

```typescript
const selectPickupLocation = async (location: LocationSuggestion) => {
  try {
    const details = await getPlaceDetails(location.placeId);
    setForm((prev) => ({
      ...prev,
      pickupAddress: details.formattedAddress,
      pickupLat: details.lat,
      pickupLng: details.lng,
    }));
    setShowPickupDropdown(false);
  } catch (error) {
    console.error("Failed to get place details:", error);
    toast.error("Failed to get location details");
  }
};
```

### Step 5: Wire Up Job Creation

Update handleSubmit to use createJob API:

```typescript
const handleSubmit = async () => {
  // ... validation ...

  try {
    const jobPayload: CreateJobPayload = {
      customerId: form.customerId,
      passengerName: form.passengerName,
      phone: form.phone,
      email: form.email,
      pickupAddress: form.pickupAddress,
      pickupLat: form.pickupLat!,
      pickupLng: form.pickupLng!,
      dropoffAddress: form.dropoffAddress,
      dropoffLat: form.dropoffLat!,
      dropoffLng: form.dropoffLng!,
      tariffId: form.tariffId,
      estimatedDistance: form.estimatedDistance!,
      estimatedFare: form.estimatedFare!,
      baseFare: form.baseFare,
      distanceFare: form.distanceFare,
      waitingFare: form.waitingFare,
      scheduledFor:
        form.scheduledFor === "later"
          ? new Date(`${form.scheduledDate}T${form.scheduledTime}`)
          : new Date(),
      notes: form.notes,
      validationCode: form.validationCode,
      passengers: form.passengers,
      bags: form.bags,
      wheelchairs: form.wheelchairs,
      vehiclesNeeded: form.vehiclesNeeded,
      paymentMethod: form.paymentMethod,
      paymentIntentId: paymentIntentId,
      driverAssignment: form.driverAssignment,
      driverId: form.selectedDriverId,
    };

    const response = await createJob(jobPayload);
    toast.success(response.message);
    clearForm();
  } catch (error) {
    console.error("Job creation failed:", error);
    toast.error("Failed to create job");
  }
};
```

## Environment Variables Needed

### Backend `.env`

```bash
# Already configured
DATABASE_URL="postgresql://..."
JWT_SECRET="..."
```

### Frontend `.env`

```bash
VITE_API_URL=http://localhost:5000/api
VITE_GOOGLE_MAPS_API_KEY=your_google_maps_api_key_here
```

## Testing Checklist

### Backend

- [ ] Start backend server
- [ ] Test customer search: `GET /api/customers/search?q=john`
- [ ] Test customer details: `GET /api/customers/{id}`
- [ ] Test job creation: `POST /api/dispatch/jobs`

### Frontend

- [ ] Customer search dropdown shows results
- [ ] Selecting customer auto-fills form
- [ ] Location autocomplete shows suggestions
- [ ] Selecting location fills coordinates
- [ ] Fare calculation updates automatically
- [ ] Job creation succeeds
- [ ] Real-time update appears in job list

## Next Steps

1. ✅ Backend customer routes created
2. ✅ Backend customers route registered
3. ✅ Frontend services created
4. ⏳ Update JobComposerComplete to use APIs
5. ⏳ Get Google Maps API key
6. ⏳ Test end-to-end flow
7. ⏳ Add error handling
8. ⏳ Add loading states
9. ⏳ Implement Stripe payment

## API Key Setup Guide

### Google Maps API

1. Go to Google Cloud Console
2. Enable APIs:
   - Places API
   - Geocoding API
   - Distance Matrix API
   - Directions API (for route drawing)
3. Create API key
4. Add to `.env`: `VITE_GOOGLE_MAPS_API_KEY=...`
5. Restrict key to your domain

### Stripe (for card payments)

1. Get Stripe account
2. Get publishable key and secret key
3. Add to frontend `.env`: `VITE_STRIPE_PUBLISHABLE_KEY=...`
4. Add to backend `.env`: `STRIPE_SECRET_KEY=...`
5. Create payment intent endpoint in backend

## Company Scoping

All APIs are properly scoped to company:

- ✅ Customer search limited to dispatcher's company
- ✅ Job creation automatically uses dispatcher's company
- ✅ Driver selection limited to company drivers
- ✅ Jobs listing filtered by company
- ✅ Socket events broadcast to company room only

## Real-time Updates

Socket events emitted:

- `ride:created` - When new job is created
- `ride:updated` - When job is assigned
- `ride:assigned` - To specific driver when assigned
- `ride:cancelled` - When job is cancelled

Frontend listens to these events in `useDispatchController.ts`
