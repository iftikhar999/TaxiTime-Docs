# A&B TAXI - Quick Command Reference

## 🚀 Essential Commands

### Backend

```bash
# Navigate to backend
cd /Applications/A_B_TAXI/backend

# Start server
npm start

# Run comprehensive tests
node test-system-complete.js

# Check server status
lsof -ti:3000

# Database operations
npx prisma studio              # Open Prisma Studio
npx prisma db push             # Push schema changes
node prisma/seed-final-complete.js  # Seed database
```

### Owner Panel (Frontend)

```bash
# Navigate to owner panel
cd /Applications/A_B_TAXI/frontend/owner-panel

# Install dependencies
npm install

# Start development server
npm start

# Build for production
npm run build

# Check for errors
npm run build 2>&1 | grep -i error
```

### Driver App

```bash
# Navigate to driver app
cd /Applications/A_B_TAXI/DriverAppTemp

# Install dependencies
npm install

# iOS
npx react-native run-ios

# Android
npx react-native run-android

# Start metro bundler
npx react-native start
```

---

## 🔍 Testing Commands

### Run System Tests

```bash
cd /Applications/A_B_TAXI/backend
node test-system-complete.js
```

### Test Database Connection

```bash
cd /Applications/A_B_TAXI/backend
node -e "const { PrismaClient } = require('@prisma/client'); const prisma = new PrismaClient(); prisma.companyZone.count().then(c => console.log('Zones:', c)).finally(() => prisma.\$disconnect());"
```

### Test API Endpoint

```bash
# Login
curl -X POST http://localhost:3000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"owner@elitecitytaxi.com","password":"password123"}'

# Get zones (replace TOKEN with actual token)
curl http://localhost:3000/api/owner/zones \
  -H "Authorization: Bearer TOKEN"
```

---

## 📊 Monitoring Commands

### Check Server Status

```bash
# Check if backend is running
lsof -ti:3000

# Kill backend server
kill $(lsof -ti:3000)

# Check Node processes
ps aux | grep node
```

### Database Status

```bash
cd /Applications/A_B_TAXI/backend

# Count records
npx prisma db execute --stdin <<< "SELECT
  (SELECT COUNT(*) FROM company_zones) as zones,
  (SELECT COUNT(*) FROM company_tariffs) as tariffs,
  (SELECT COUNT(*) FROM companies) as companies,
  (SELECT COUNT(*) FROM users WHERE role='DRIVER') as drivers;"
```

### Check Logs

```bash
# Backend logs
tail -f /Applications/A_B_TAXI/backend/backend.log

# Owner panel logs (during development)
# Check browser console (F12)
```

---

## 🔧 Troubleshooting

### Backend Won't Start

```bash
# Check if port 3000 is in use
lsof -ti:3000

# Kill process on port 3000
kill $(lsof -ti:3000)

# Check Node version
node --version  # Should be v18+

# Reinstall dependencies
cd /Applications/A_B_TAXI/backend
rm -rf node_modules
npm install
```

### Database Issues

```bash
cd /Applications/A_B_TAXI/backend

# Reset database (CAUTION: Deletes all data)
npx prisma db push --force-reset

# Re-seed database
node prisma/seed-final-complete.js

# Check database connection
npx prisma db pull
```

### Frontend Build Errors

```bash
cd /Applications/A_B_TAXI/frontend/owner-panel

# Clear cache
rm -rf node_modules build
npm install

# Check for ESLint errors
npm run build 2>&1 | grep "Line"

# Fix ESLint issues
npm run build 2>&1 | tee build-errors.log
```

### Driver App Issues

```bash
cd /Applications/A_B_TAXI/DriverAppTemp

# Clear React Native cache
npx react-native start --reset-cache

# Clear watchman
watchman watch-del-all

# Clean iOS build
cd ios && pod install && cd ..
rm -rf ios/build

# Clean Android build
cd android && ./gradlew clean && cd ..
```

---

## 📁 Important Files

### Configuration Files

```
/Applications/A_B_TAXI/backend/.env                          # Backend environment
/Applications/A_B_TAXI/frontend/owner-panel/.env             # Owner panel environment
/Applications/A_B_TAXI/DriverAppTemp/.env                    # Driver app environment
```

### Key Source Files

```
# Backend
/Applications/A_B_TAXI/backend/server.js
/Applications/A_B_TAXI/backend/routes/owner-zones.js
/Applications/A_B_TAXI/backend/routes/owner-tariffs.js
/Applications/A_B_TAXI/backend/prisma/schema.prisma

# Owner Panel
/Applications/A_B_TAXI/frontend/owner-panel/src/pages/Zones.js
/Applications/A_B_TAXI/frontend/owner-panel/src/components/ZoneManagement/GoogleMapDrawing.js

# Driver App
/Applications/A_B_TAXI/DriverAppTemp/src/services/api.js
/Applications/A_B_TAXI/DriverAppTemp/src/services/zoneService.js
/Applications/A_B_TAXI/DriverAppTemp/src/services/tariffService.js
/Applications/A_B_TAXI/DriverAppTemp/src/config/environment.js
```

### Documentation

```
/Applications/A_B_TAXI/docs/GOOGLE_MAPS_SETUP.md
/Applications/A_B_TAXI/docs/ZONE_MANAGEMENT_IMPROVEMENTS.md
/Applications/A_B_TAXI/docs/DRIVER_APP_IMPROVEMENT_PLAN.md
/Applications/A_B_TAXI/docs/SYSTEM_VALIDATION_REPORT.md
```

---

## 🔐 Default Credentials

### Super Admin

- **Email**: `admin@abtaxi.com`
- **Password**: `password123`

### Company Owners

- **Elite City Taxi**: `owner@elitecitytaxi.com` / `password123`
- **Metro Cab Services**: `owner@metrocab.com` / `password123`
- **Swift Rides**: `owner@swiftrides.com` / `password123`

### Drivers

Use format: `driver{N}@elitecitytaxi.com` where N = 1-12

- **Password**: `password123`

---

## 🌍 API Configuration

### Google Maps API Key

```
AIzaSyBhcA7J8ZefAwlzhuYUNDIf_W3Yzy_16gA
```

### Backend URLs

- **Development**: `http://localhost:3000`
- **API Base**: `http://localhost:3000/api`
- **Socket**: `http://localhost:3000`

---

## 📦 Package Management

### Update All Dependencies

```bash
# Backend
cd /Applications/A_B_TAXI/backend
npm update

# Owner Panel
cd /Applications/A_B_TAXI/frontend/owner-panel
npm update

# Driver App
cd /Applications/A_B_TAXI/DriverAppTemp
npm update
```

### Check for Vulnerabilities

```bash
npm audit
npm audit fix
```

---

## 🎯 Common Tasks

### Create New Zone

1. Navigate to Owner Panel
2. Login with owner credentials
3. Go to "Zones" page
4. Click "Draw Zone" or "Use Template"
5. Draw on Google Maps
6. Fill in zone details
7. Click "Create Zone"

### Test Fare Calculation

```bash
cd /Applications/A_B_TAXI/backend
node -e "
const baseFare = 5;
const perKmRate = 2;
const perMinuteRate = 0.5;
const distance = 10;
const duration = 20;
const total = baseFare + (perKmRate * distance) + (perMinuteRate * duration);
console.log('Fare:', total);
"
```

### Check Zone Geometry

```bash
cd /Applications/A_B_TAXI/backend
node -e "
const { PrismaClient } = require('@prisma/client');
const prisma = new PrismaClient();
prisma.companyZone.findMany({ select: { id: true, zoneName: true, geometryType: true } })
  .then(zones => console.log(JSON.stringify(zones, null, 2)))
  .finally(() => prisma.\$disconnect());
"
```

---

## 🚨 Emergency Commands

### Stop All Services

```bash
# Kill backend
kill $(lsof -ti:3000)

# Kill React dev server (owner panel)
kill $(lsof -ti:3001)

# Kill React Native metro
pkill -f "react-native"
```

### Complete Reset (CAUTION)

```bash
# Stop all services
kill $(lsof -ti:3000)
kill $(lsof -ti:3001)
pkill -f "react-native"

# Reset backend
cd /Applications/A_B_TAXI/backend
rm -rf node_modules
npm install
npx prisma db push --force-reset
node prisma/seed-final-complete.js

# Reset owner panel
cd /Applications/A_B_TAXI/frontend/owner-panel
rm -rf node_modules build
npm install

# Reset driver app
cd /Applications/A_B_TAXI/DriverAppTemp
rm -rf node_modules
npm install
```

---

## 📊 Quick Health Check

Run this to check everything:

```bash
cd /Applications/A_B_TAXI/backend && node test-system-complete.js
```

Expected output: `🎉 ALL CRITICAL TESTS PASSED!` with `🎯 Success Rate: 100.0%`

---

## 💡 Pro Tips

1. **Always check backend is running** before testing frontend
2. **Use Prisma Studio** for visual database management: `npx prisma studio`
3. **Check browser console** for frontend errors (F12)
4. **Keep terminal logs visible** when developing
5. **Run tests after major changes**: `node test-system-complete.js`
6. **Use Git** to track changes before making major modifications

---

**Last Updated**: 2025  
**Maintained By**: GitHub Copilot  
**Version**: 1.0
