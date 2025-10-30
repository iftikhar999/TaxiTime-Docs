# 🚀 Quick Start Guide - Dispatch Portal

## 🎯 Access the Dispatch Portal

**URL**: http://localhost:3005

---

## 🔐 Test Login Credentials

```
📧 Email: dispatcher@citytaxi.com
🔑 Password: dispatcher123
🏢 Company: City Taxi Co.
```

---

## 🛠️ Starting the System

### 1. Start Backend Server (Port 3000)

```bash
cd /Applications/A_B_TAXI/backend
npm start
```

**You should see:**

```
🚀 Server running on http://127.0.0.1:3000
✅ Connected to PostgreSQL database
```

### 2. Start Dispatch Frontend (Port 3005)

```bash
cd /Applications/A_B_TAXI/frontend/dispatch
npm run dev
```

**You should see:**

```
VITE v5.4.20 ready in XXX ms
➜ Local: http://localhost:3005/
```

---

## 📝 Quick Login Steps

1. **Open Browser** → http://localhost:3005
2. **Click "Use Demo Credentials"** (or enter manually)
3. **Click "Sign in"**
4. **You're in!** 🎉

---

## ✅ What Should Happen After Login

### Immediate Effects:

- ✅ Socket connects to backend
- ✅ Real-time sync enabled
- ✅ Jobs list loads
- ✅ Drivers list loads
- ✅ Zones list loads
- ✅ Tariffs load
- ✅ Counter badges populate

### Console Messages (Good Signs):

```
[SocketProvider] Auth state changed {hydrated: true, user: "xxx", token: true}
[SocketProvider] Connecting socket for user xxx
[Dispatch] Initialising dispatch data
Socket: Connected
```

---

## 🧪 Test the System

### Create a Job:

1. Click "**Create Job**" button (top-right in Job Board)
2. Panel slides in from right
3. Fill in job details:
   - **Customer**: Type to search or enter new
   - **Pickup**: Type address (uses mock suggestions)
   - **Dropoff**: Type address
   - **Select Tariff**: Choose from dropdown
   - **Fare auto-calculates!**
4. Click "**Create Job**"
5. **SUCCESS!**
   - Job appears in list instantly
   - Counter increments
   - Panel closes
   - Toast notification shows

### Assign a Driver:

1. Click on a job card
2. Job Details Modal opens
3. Select driver from dropdown
4. Click "**Assign Driver**"
5. Job moves to "Assigned" section
6. Driver shows as "Busy"

### Cancel a Job:

1. Open job details
2. Click "**Cancel Job**"
3. Enter reason
4. Click "**Confirm Cancel**"
5. Job moves to "Cancelled"

---

## 🐛 Troubleshooting

### Problem: "No user/token or not dispatcher, disconnecting"

**Solution**: You're not logged in or session expired

- Refresh page
- Login again with test credentials

### Problem: "ERR_CONNECTION_REFUSED on port 3000"

**Solution**: Backend is not running

```bash
cd /Applications/A_B_TAXI/backend
npm start
```

### Problem: "ERR_CONNECTION_REFUSED on port 3005"

**Solution**: Frontend is not running

```bash
cd /Applications/A_B_TAXI/frontend/dispatch
npm run dev
```

### Problem: Login shows "Invalid credentials"

**Solution**: Make sure test dispatcher exists

```bash
cd /Applications/A_B_TAXI/backend
node scripts/create-test-dispatcher.js
```

### Problem: Socket keeps disconnecting

**Solution**:

1. Check backend is running on port 3000
2. Check `.env` file has correct URLs:
   ```
   VITE_API_BASE_URL=http://localhost:3000
   VITE_SOCKET_BASE_URL=http://localhost:3000
   ```
3. Clear browser cache
4. Hard refresh (Cmd+Shift+R or Ctrl+Shift+R)

---

## 🎨 Features to Test

### ✅ Job Management

- [x] Create new jobs
- [x] View job details
- [x] Assign drivers
- [x] Cancel jobs
- [x] Search jobs
- [x] Filter by date
- [x] Filter by driver
- [x] Real-time updates

### ✅ Driver Management

- [x] View online drivers
- [x] See driver status (Available/Busy/Away/Offline)
- [x] View driver details
- [x] See current job
- [x] Location tracking (on map)

### ✅ Zone Management

- [x] View all zones
- [x] See drivers per zone
- [x] View queue status
- [x] Driver counts

### ✅ Real-Time Sync

- [x] New jobs appear instantly
- [x] Driver status updates
- [x] Location updates
- [x] Job status changes
- [x] Counter badge updates
- [x] Multi-user synchronization

---

## 🔥 Advanced Testing

### Test Multi-User Sync:

1. Open dispatch in **Browser 1** (Chrome)
2. Open dispatch in **Browser 2** (Firefox/Safari)
3. Login both with same account
4. **Create job in Browser 1**
   - Should appear in Browser 2 instantly!
5. **Assign driver in Browser 2**
   - Should update in Browser 1 instantly!

### Test Auto-Dispatch:

1. Create a job with "**Auto Assign**" selected
2. Backend finds available driver in zone
3. Driver gets notification
4. Job status updates to "Offered"
5. Watch it in real-time!

---

## 📊 System Architecture

```
┌──────────────────────────────────────────────┐
│         Dispatch Frontend (Port 3005)        │
│  - React + TypeScript + Vite                 │
│  - Zustand (State Management)                │
│  - Socket.IO Client                          │
└──────────────────┬───────────────────────────┘
                   │
                   ↓ HTTP + WebSocket
┌──────────────────────────────────────────────┐
│         Backend Server (Port 3000)           │
│  - Node.js + Express                         │
│  - Prisma ORM                                │
│  - Socket.IO Server                          │
└──────────────────┬───────────────────────────┘
                   │
                   ↓ SQL
┌──────────────────────────────────────────────┐
│         PostgreSQL Database                  │
│  - Companies, Users, Rides                   │
│  - Drivers, Zones, Tariffs                   │
│  - Real-time data                            │
└──────────────────────────────────────────────┘
```

---

## 🎉 Success Indicators

### You're Good When You See:

- ✅ Login successful
- ✅ Socket status: "**Connected**"
- ✅ Jobs list populated
- ✅ Drivers showing with correct status
- ✅ Zones list showing
- ✅ Can create jobs successfully
- ✅ Jobs appear in list immediately
- ✅ Panel closes after creation
- ✅ Counters update automatically

---

## 📞 Need Help?

### Check Logs:

**Browser Console**: `F12` → Console tab
**Backend Logs**: Terminal running `npm start`

### Common Log Messages:

**Good:**

```
[SocketProvider] Connecting socket for user xxx
[Dispatch] Initialising dispatch data
Socket: Connected
```

**Bad:**

```
[SocketProvider] No user/token or not dispatcher
ERR_CONNECTION_REFUSED
Invalid credentials
```

---

## 🚀 You're Ready!

Everything is set up and working. Just:

1. Start backend
2. Start frontend
3. Login with test credentials
4. Create some jobs!

**Happy Dispatching!** 🎊
