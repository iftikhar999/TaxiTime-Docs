# Dispatch Portal - Developer Quick Reference

## 🚀 Getting Started (5 Minutes)

### 1. Clone & Install

```bash
cd /Applications/A_B_TAXI/frontend/dispatch
npm install
```

### 2. Environment Variables

Create `.env`:

```bash
VITE_API_BASE_URL=http://localhost:3000
VITE_SOCKET_URL=http://localhost:3000
VITE_GOOGLE_MAPS_API_KEY=your_key_here
VITE_STRIPE_PUBLIC_KEY=pk_test_...
```

### 3. Start Development Server

```bash
npm run dev
# Opens on http://localhost:3005
```

### 4. Login Credentials

```
Email: dispatcher@citytaxi.com
Password: dispatcher123
```

---

## 📁 Key Files Locations

| Purpose              | Path                                                              |
| -------------------- | ----------------------------------------------------------------- |
| **Main App**         | `/frontend/dispatch/src/App.tsx`                                  |
| **Job Board**        | `/frontend/dispatch/src/components/jobs/JobBoard.tsx`             |
| **Job Creator**      | `/frontend/dispatch/src/components/jobs/JobComposer.tsx`          |
| **Map View**         | `/frontend/dispatch/src/components/map/DispatchMap.tsx`           |
| **Driver Panel**     | `/frontend/dispatch/src/components/drivers/DriverStatusPanel.tsx` |
| **Zone Queue**       | `/frontend/dispatch/src/components/zones/ZoneQueuePanel.tsx`      |
| **Store**            | `/frontend/dispatch/src/store/useDispatchStore.ts`                |
| **Auth Store**       | `/frontend/dispatch/src/store/useAuthStore.ts`                    |
| **Socket Provider**  | `/frontend/dispatch/src/providers/SocketProvider.tsx`             |
| **Data Controller**  | `/frontend/dispatch/src/hooks/useDispatchController.ts`           |
| **API Client**       | `/frontend/dispatch/src/services/api.ts`                          |
| **Endpoints Config** | `/frontend/dispatch/src/config/endpoints.ts`                      |

---

## 🎯 Common Tasks

### Add a New Form Field

```typescript
// 1. Update form state in JobComposer.tsx
const [form, setForm] = useState({
  // ... existing fields
  newField: "",
});

// 2. Add input
<input
  value={form.newField}
  onChange={(e) => handleChange("newField", e.target.value)}
/>;

// 3. Include in API call
await createJob({
  ...form,
  newField: form.newField,
});
```

### Add a Socket Event Handler

```typescript
// In useDispatchController.ts

useEffect(() => {
  if (!socket || !connected) return;

  const handleMyEvent = (data: any) => {
    console.log("[Socket] My event", data);
    // Update store
    updateSomething(data);
  };

  socket.on("my_event", handleMyEvent);

  return () => {
    socket.off("my_event", handleMyEvent);
  };
}, [socket, connected]);
```

### Add a New API Endpoint

```typescript
// 1. Define in endpoints.ts
export const MyEndpoint = {
  DO_SOMETHING: "/api/my-endpoint/action",
};

// 2. Use in service/controller
const response = await api.post(MyEndpoint.DO_SOMETHING, { data });
```

### Add Store Action

```typescript
// In useDispatchStore.ts

interface DispatchState {
  // ... existing state
  myNewAction: (param: string) => void;
}

export const useDispatchStore = create<DispatchState>((set, get) => ({
  // ... existing state

  myNewAction: (param) => {
    set({ loading: true });

    try {
      // Do something
      set({ myData: newValue, loading: false });
    } catch (error) {
      set({ error: error.message, loading: false });
    }
  },
}));
```

---

## 🐛 Debugging Tips

### Check Authentication

```typescript
// In browser console
localStorage.getItem("auth-storage");
// Should show: {"state":{"user":{...},"token":"jwt..."}}
```

### Monitor Socket Connection

```typescript
// In browser console
window.socket = io("http://localhost:3000/dispatch");
window.socket.on("connect", () => console.log("Connected!"));
window.socket.on("disconnect", () => console.log("Disconnected"));
```

### View Store State

```typescript
// Add to any component
console.log("Store:", useDispatchStore.getState());
```

### API Call Tracing

```typescript
// In api.ts, add interceptor
apiClient.interceptors.request.use((config) => {
  console.log("→ API Request:", config.method?.toUpperCase(), config.url);
  return config;
});

apiClient.interceptors.response.use((response) => {
  console.log("← API Response:", response.status, response.config.url);
  return response;
});
```

---

## ⚠️ Common Errors & Fixes

### Error: "Maximum update depth exceeded"

**Cause**: Object destructuring in Zustand selector  
**Fix**: Use individual selectors

```typescript
// ❌ Bad
const { a, b } = useStore((state) => ({ a: state.a, b: state.b }));

// ✅ Good
const a = useStore((state) => state.a);
const b = useStore((state) => state.b);
```

### Error: "Cannot read property 'coordinates' of undefined"

**Cause**: Driver position data missing  
**Fix**: Add null checks

```typescript
// ✅ Safe
{
  driver.position && (
    <Marker position={[driver.position.latitude, driver.position.longitude]} />
  );
}
```

### Error: "Socket not connected"

**Cause**: Auth token expired or socket server down  
**Fix**: Check token and restart backend

```bash
# Check backend logs
tail -f /Applications/A_B_TAXI/backend/server.log

# Restart backend
cd /Applications/A_B_TAXI/backend
npm run dev
```

### Error: "401 Unauthorized"

**Cause**: JWT token expired  
**Fix**: Logout and login again

```typescript
// Or manually refresh
const logout = useAuthStore((state) => state.logout);
logout();
```

---

## 🧪 Testing Scenarios

### Test Auto-Dispatch

1. Create a driver in zone A
2. Set driver status to AVAILABLE
3. Create job with pickup in zone A
4. Verify driver receives offer (check driver app logs)
5. Driver accepts → job moves to ASSIGNED
6. Driver rejects → next driver in queue offered

### Test Queue Order (FIFO)

1. Add 3 drivers to zone A (D1, D2, D3)
2. Create job → D1 gets offer
3. D1 accepts → D1 moves to back of queue
4. Create another job → D2 gets offer
5. Verify order maintained

### Test Real-Time Updates

1. Open dispatch portal in browser
2. Open driver app on phone/emulator
3. Change driver status → verify panel updates instantly
4. Move driver GPS → verify map marker moves
5. Create job → verify it appears in board

---

## 📊 Performance Monitoring

### Bundle Size

```bash
npm run build
# Check dist/ folder size
du -sh dist/
```

### React DevTools Profiler

1. Install React DevTools extension
2. Open DevTools → Profiler tab
3. Click Record
4. Perform actions (create job, etc.)
5. Check for slow renders

### Network Tab

1. Open DevTools → Network
2. Filter by "WS" to see WebSocket
3. Check message frequency
4. Verify no excessive polling

---

## 🔧 Useful Commands

```bash
# Frontend
cd /Applications/A_B_TAXI/frontend/dispatch

npm run dev              # Start dev server
npm run build            # Production build
npm run preview          # Preview production build
npm run lint             # Check for issues
npm run type-check       # TypeScript validation

# Backend
cd /Applications/A_B_TAXI/backend

npm run dev              # Start with nodemon
node server.js           # Start production
npm test                 # Run tests
npx prisma studio        # Open database GUI
npx prisma migrate dev   # Run migrations

# Update dispatcher password
node update-dispatcher-password.js

# Seed test data
node scripts/seed-test-data.js

# Check API health
curl http://localhost:3000/api/health
```

---

## 📚 API Endpoints Reference

### Authentication

```bash
POST /api/auth/login
Body: { email: string, password: string }
Returns: { token: string, user: User }
```

### Rides/Jobs

```bash
GET /api/rider/ride/request?status=pending,sending,accepted
Returns: Ride[]

POST /api/rider/ride/request
Body: { pickupLocation, dropoffLocation, ... }
Returns: Ride

PUT /api/admin/rides/:id/assign
Body: { driverId: string }
Returns: Ride

PUT /api/admin/rides/:id/cancel
Body: { reason: string }
Returns: Ride
```

### Drivers

```bash
GET /api/admin/driver/getOnlineDriverList
Returns: Driver[]

GET /api/admin/driver/:id
Returns: Driver
```

### Zones

```bash
GET /api/admin/zone/getAllZones
Returns: Zone[]
```

### Tariffs

```bash
GET /api/admin/tariff/getAllTariffs
Returns: Tariff[]
```

---

## 🎨 Styling Guide

### Color Palette (Light Theme)

```typescript
// Backgrounds
bg - white; // Cards, panels
bg - slate - 50; // Sections, alternating rows
bg - slate - 100; // Hover states

// Borders
border - slate - 200; // Default borders
border - slate - 300; // Input borders

// Text
text - slate - 900; // Headings
text - slate - 800; // Body text
text - slate - 700; // Labels
text - slate - 600; // Subtitles
text - slate - 500; // Hints

// Primary Actions
bg - blue - 600; // Buttons
hover: bg - blue - 700;
text - blue - 700; // Links

// Success
bg - emerald - 50; // Backgrounds
text - emerald - 700; // Text
border - emerald - 300; // Borders

// Warning
bg - amber - 50;
text - amber - 700;
border - amber - 300;

// Error
bg - rose - 50;
text - rose - 700;
border - rose - 300;
```

### Common Patterns

```tsx
// Card
<div className="rounded-lg border border-slate-200 bg-white p-4 shadow-sm">
  {/* content */}
</div>

// Button Primary
<button className="rounded-md bg-blue-600 px-4 py-2 text-white shadow-sm hover:bg-blue-700">
  Action
</button>

// Button Secondary
<button className="rounded-md border border-slate-300 bg-white px-4 py-2 text-slate-700 shadow-sm hover:bg-slate-50">
  Cancel
</button>

// Input
<input
  className="w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-slate-900 focus:border-blue-500 focus:ring-2 focus:ring-blue-200"
/>

// Badge
<span className="inline-flex items-center rounded-full border border-emerald-300 bg-emerald-50 px-2 py-1 text-xs font-medium text-emerald-700">
  Available
</span>
```

---

## 🔐 Security Checklist

- [ ] JWT tokens stored securely (httpOnly cookies preferred over localStorage)
- [ ] All API calls include Authorization header
- [ ] Socket connections authenticated
- [ ] Input validation on all forms
- [ ] SQL injection prevention (using Prisma)
- [ ] XSS prevention (React escapes by default)
- [ ] CORS configured correctly
- [ ] Rate limiting on API endpoints
- [ ] Sensitive data (API keys) in .env, not committed
- [ ] Production build has source maps disabled

---

## 📞 Support

- **Documentation**: `/docs/` folder
- **Full Implementation Plan**: `DISPATCH_PORTAL_IMPLEMENTATION_PLAN.md`
- **Architecture**: `DISPATCH_ARCHITECTURE.md`
- **Gap Analysis**: `DISPATCH_GAP_ANALYSIS.md`
- **Backend API Docs**: `DRIVER_API_README.md`

---

**Last Updated**: October 14, 2025  
**For**: A_B_TAXI Dispatch Portal v1.0
