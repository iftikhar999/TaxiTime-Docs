# Login Credentials - A/B Taxi System

## Last Updated: October 8, 2025

All passwords have been reset and verified working.

---

## 🔐 Super Admin Access

**Super Admin Panel** (http://localhost:3001)

```
Email: admin@abtaxi.com
Password: admin123
Role: SUPER_ADMIN
```

**Capabilities:**

- Full system administration
- Manage all companies
- View all data
- System configuration

---

## 👔 Company Owner Access

**Owner Panel** (http://localhost:3000)

### Owner 1 - City Taxi Co Ltd

```
Email: owner@citytaxi.com
Password: owner123
Company: City Taxi Co Ltd
Company Code: CITY001
```

### Owner 2 - Elite Taxi Service

```
Email: owner@elitetaxi.com
Password: owner123
Company: Elite Taxi Service
Company Code: ELITE001
```

### Owner 3 - Metro Rides Inc

```
Email: owner@metrorides.com
Password: owner123
Company: Metro Rides Inc
Company Code: METRO001
```

**Owner Capabilities:**

- Manage company fleet (vehicles)
- Manage drivers
- Set up zones and tariffs
- View company reports
- Configure company settings
- Process payments and settlements

---

## 🚗 Driver Access

**Driver App** (Mobile or http://localhost:3002)

### Driver 1

```
Email: driver1@test.com
Password: driver123
Company: City Taxi Co Ltd
```

### Driver 2

```
Email: driver2@test.com
Password: driver123
Company: City Taxi Co Ltd
```

### Driver 3

```
Email: driver3@test.com
Password: driver123
Company: City Taxi Co Ltd
```

**Driver Capabilities:**

- Accept ride requests
- View assigned rides
- Update ride status
- Navigate to pickup/dropoff
- View earnings

---

## 🔧 Testing & Development

### Backend API

```
URL: http://localhost:3000/api
Health Check: http://localhost:3000/api/health
```

### Database

```
Host: localhost
Port: 5432
Database: databaseName
Access: Via Prisma Studio
Command: npm run db:studio
```

### Test Login Endpoints

**Login Test:**

```bash
curl -X POST http://localhost:3000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@abtaxi.com","password":"admin123"}'
```

**Owner Login Test:**

```bash
curl -X POST http://localhost:3000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"owner@citytaxi.com","password":"owner123"}'
```

---

## 📝 Notes

1. **All passwords are currently set to simple values for development**

   - Production deployment should use strong, unique passwords
   - Enable 2FA for admin accounts in production

2. **isActive and isVerified flags**

   - All accounts are set to: `isActive: true`, `isVerified: true`
   - This ensures immediate login access without verification

3. **Company Setup**

   - Each owner has a complete company profile
   - Companies are pre-configured with:
     - Legal name and brand name
     - Company code (for API access)
     - Address and contact information
     - Active status

4. **Database Seeding**
   - Run seeder: `cd /Applications/A_B_TAXI/backend && node prisma/seed-working.js`
   - Safe to run multiple times (uses upsert)
   - Won't duplicate existing users

---

## ⚠️ Troubleshooting

### Login fails with "Invalid credentials"

1. Verify backend server is running on port 3000
2. Check database connection
3. Re-run seeder: `node prisma/seed-working.js`
4. Clear browser cache and cookies

### Login fails with "Account is deactivated"

1. Run this command to activate all accounts:

```bash
cd /Applications/A_B_TAXI/backend && node -e "
const { PrismaClient } = require('@prisma/client');
const prisma = new PrismaClient();
prisma.user.updateMany({ data: { isActive: true, isVerified: true } })
  .then(() => console.log('✅ All users activated'))
  .finally(() => prisma.\$disconnect());
"
```

### Can't access owner panel features

1. Verify user has `role: 'OWNER'`
2. Verify user has a company assigned (ownedCompany relationship)
3. Check company `isActive: true`

### Port conflicts

```bash
# Kill all node processes
pkill -9 node

# Start backend on specific port
cd /Applications/A_B_TAXI/backend
PORT=3000 npm start

# Start owner panel (will auto-select available port)
cd /Applications/A_B_TAXI/frontend/owner-panel
npm start
```

---

## 🔄 Reset Instructions

If you need to completely reset the database and users:

```bash
cd /Applications/A_B_TAXI/backend

# Reset database
npx prisma migrate reset --force

# Run working seeder
node prisma/seed-working.js
```

This will:

1. Drop all tables
2. Recreate schema
3. Populate with test users
4. Set all passwords correctly

---

## 📞 Support

For login issues or credential problems, check:

1. Backend logs: `/Applications/A_B_TAXI/backend/backend.log`
2. Database via Prisma Studio: `npm run db:studio`
3. User table directly in PostgreSQL
