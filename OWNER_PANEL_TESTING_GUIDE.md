# Owner Panel - Quick Start & Testing Guide

## 🚀 Quick Start

### 1. Start Backend

```bash
cd /Applications/A_B_TAXI/backend
npm start
# Backend runs on http://localhost:3000
```

### 2. Start Owner Panel

```bash
cd /Applications/A_B_TAXI/frontend/owner-panel
npm start
# Frontend runs on http://localhost:3001
```

### 3. Login

- URL: http://localhost:3001/login
- Test Account: `owner1@citytaxico.com` / `password123`

---

## ✅ Testing Checklist

### Login & Auth

- [ ] Can login with owner credentials
- [ ] Redirected to `/dashboard` after login
- [ ] Token persists on page refresh
- [ ] Logout works and redirects to `/login`
- [ ] Cannot access protected routes when logged out

### Dashboard

- [ ] Dashboard loads without errors
- [ ] KPI cards show numbers (revenue, rides, drivers, vehicles)
- [ ] Charts render (revenue trend, rides overview, fleet status)
- [ ] Period selector works (7d, 30d, 90d)
- [ ] Quick action buttons navigate correctly

### Drivers Page

- [ ] Driver list loads
- [ ] Search works (by name, email, phone)
- [ ] Status filter works (all, active, pending, inactive, suspended)
- [ ] Stat cards show correct counts
- [ ] Can click "Add Driver" and modal opens
- [ ] Can create new driver (with firstName, lastName, email, phone, licenseNumber)
- [ ] Can edit existing driver
- [ ] Can change driver status
- [ ] Can delete driver (with confirmation)

### Fleet Page

- [ ] Vehicle list loads
- [ ] Search works (by make, model, license plate)
- [ ] Status filter works (all, ACTIVE, INACTIVE, MAINTENANCE)
- [ ] Stat cards show correct counts
- [ ] Can click "Add Vehicle" and modal opens
- [ ] Can create new vehicle (required: make, model, year, licensePlate, vehicleType)
- [ ] Vehicle type dropdown has options (SEDAN, SUV, HATCHBACK, VAN, LUXURY, ELECTRIC)
- [ ] Driver assignment dropdown shows driver names
- [ ] Can edit existing vehicle
- [ ] Can delete vehicle (with confirmation)

### Navigation

- [ ] Sidebar navigation works
- [ ] All menu items are accessible
- [ ] Active page is highlighted
- [ ] Responsive on mobile

---

## 🐛 Common Issues & Solutions

### Issue: Login fails with 401

**Solution**: Check that backend is running and user exists in database

### Issue: "Cannot read property of undefined" on Dashboard

**Solution**: Fixed! Dashboard now handles missing data gracefully

### Issue: Vehicle type dropdown empty

**Solution**: Fixed! Now uses static enum values matching backend

### Issue: Driver assignment not working

**Solution**: Fixed! Now uses driver.userId instead of driver.id

### Issue: API calls fail with CORS error

**Solution**: Proxy configured in package.json handles this

---

## 📊 Test Data

### Test Accounts

```
Owner 1: owner1@citytaxico.com / password123 (City Taxi Co.)
Owner 2: owner2@metrorides.com / password123 (Metro Rides)
Owner 3: owner3@urbantransport.com / password123 (Urban Transport)
Owner 4: owner4@quickcab.com / password123 (Quick Cab)
```

### Expected Data

Each company should have:

- Drivers (if seeded)
- Vehicles (if seeded)
- Dashboard KPIs (may be 0 if no rides)

---

## 🔍 Debugging

### Check API Responses

1. Open Browser DevTools (F12)
2. Go to Network tab
3. Filter by "Fetch/XHR"
4. Watch API calls and responses

### Common API Endpoints

```
POST /api/auth/login
GET /api/auth/profile
GET /api/owner/analytics/dashboard?period=7d
GET /api/owner/company
GET /api/owner/vehicles?page=1&limit=20
GET /api/owner/drivers?page=1&limit=20
POST /api/owner/vehicles
POST /api/owner/drivers
```

### Check Console for Errors

```javascript
// Should see no errors
// Auth flow logs:
"Loading user profile...";
"User loaded successfully";
```

---

## 🧪 Manual Test Script

```
1. LOGIN TEST
   - Go to http://localhost:3001/login
   - Enter: owner1@citytaxico.com / password123
   - Click "Sign In"
   - Expected: Redirect to dashboard
   - Check: Token in localStorage

2. DASHBOARD TEST
   - Check: All KPI cards have numbers
   - Check: Charts render
   - Change period: Click "Last 30 Days"
   - Check: Data updates

3. DRIVERS TEST
   - Click "Drivers" in sidebar
   - Check: List of drivers loads
   - Click "Add Driver"
   - Fill form:
     * First Name: John
     * Last Name: Doe
     * Email: john.doe.test@example.com
     * Phone: +1234567890
     * License Number: DL123456
     * Status: active
   - Click "Add Driver"
   - Check: Success message
   - Check: Driver appears in list

4. FLEET TEST
   - Click "Fleet" in sidebar
   - Check: List of vehicles loads
   - Click "Add Vehicle"
   - Fill form:
     * Make: Toyota
     * Model: Camry
     * Year: 2023
     * Color: Silver
     * License Plate: ABC123
     * Vehicle Type: SEDAN
     * Capacity: 4
   - Click "Add Vehicle"
   - Check: Success message
   - Check: Vehicle appears in list

5. SEARCH/FILTER TEST
   - In Drivers page, type name in search
   - Check: List filters
   - Select status filter: "active"
   - Check: Only active drivers shown

6. EDIT TEST
   - Click edit icon on any driver
   - Change phone number
   - Click "Update Driver"
   - Check: Success message
   - Check: Changes reflected in list

7. DELETE TEST
   - Click delete icon on a test record
   - Confirm deletion
   - Check: Success message
   - Check: Record removed from list

8. LOGOUT TEST
   - Click user menu (top right)
   - Click "Logout"
   - Check: Redirected to login
   - Try to access /dashboard directly
   - Check: Redirected back to login
```

---

## ✅ Success Criteria

All tests pass if:

1. ✅ Login works and persists
2. ✅ Dashboard loads without errors
3. ✅ Can list drivers/vehicles
4. ✅ Can create new records
5. ✅ Can edit existing records
6. ✅ Can delete records
7. ✅ Search/filter works
8. ✅ No console errors
9. ✅ Proper error messages on failures
10. ✅ Responsive UI

---

## 📞 Support

If issues persist:

1. Check backend logs in terminal
2. Check browser console for errors
3. Check Network tab for failed API calls
4. Verify database has test data
5. Restart both backend and frontend

---

## 🎯 Next Features to Test (When Implemented)

- [ ] Settings page (profile, operational, notifications)
- [ ] Zones management
- [ ] Tariffs management
- [ ] Billing/invoicing
- [ ] Reports generation
- [ ] Real-time updates via WebSocket
- [ ] Document upload/management
