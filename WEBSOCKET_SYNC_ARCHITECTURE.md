# 🔄 Real-Time Synchronization - Cross-Application Integration Guide

## Overview

This document ensures all applications (Driver App, Owner Panel, Super Admin Panel, Dispatch System, Website) are synchronized in real-time using WebSocket events.

---

## 🏗️ Current WebSocket Architecture

### **Backend Socket Namespaces**

Location: `/Applications/A_B_TAXI/backend/server.js`

```javascript
const io = new Server(server, {
  cors: {
    origin: ALL_FRONTEND_URLS,
    credentials: true,
  },
});

// Namespaces:
const dispatchNamespace = io.of("/dispatch"); // Dispatchers & Admins
const customerNamespace = io.of("/customer"); // Passengers
const driverNamespace = io.of("/driver"); // Drivers
const mainNamespace = io; // Legacy/General
```

### **Current Applications Using WebSocket**

1. ✅ **Driver App** (React Native) - `/driver` namespace
2. ✅ **Super Admin Panel** (React) - `/dispatch` namespace
3. ❓ **Owner Panel** (React) - Need to check
4. ❓ **Dispatch System** (React) - Need to check
5. ❓ **Website** (Next.js) - Need to check

---

## 📡 WebSocket Event Mapping

### **Job Lifecycle Events**

| Event Name         | Sender  | Receiver                 | Purpose                 | Current Status |
| ------------------ | ------- | ------------------------ | ----------------------- | -------------- |
| `job_created`      | Backend | Dispatch, Owner          | New job created         | ✅ Dispatch    |
| `job_offer`        | Backend | Driver                   | Job offered to driver   | ✅ Driver App  |
| `job:accept`       | Driver  | Backend                  | Driver accepts job      | ✅ Driver App  |
| `job:reject`       | Driver  | Backend                  | Driver rejects job      | ✅ Driver App  |
| `job_assigned`     | Backend | Driver, Dispatch, Owner  | Job assigned to driver  | ✅ Driver App  |
| `job_updated`      | Backend | All                      | Job status/data changed | ✅ Driver App  |
| `job_cancelled`    | Any     | All                      | Job cancelled           | ✅ Driver App  |
| `job_completed`    | Driver  | Backend, Dispatch, Owner | Trip completed          | ⚠️ Needs sync  |
| `payment_received` | Driver  | Backend, Owner           | Payment collected       | ❌ Missing     |

### **Driver Status Events**

| Event Name                  | Sender   | Receiver               | Purpose                     | Current Status |
| --------------------------- | -------- | ---------------------- | --------------------------- | -------------- |
| `driver:status:update`      | Driver   | Dispatch, Owner, Admin | Driver status changed       | ✅ Driver App  |
| `driver:status:broadcast`   | Driver   | Dispatch               | Broadcast current status    | ✅ Driver App  |
| `dispatcher:request:status` | Dispatch | Driver                 | Request driver status       | ✅ Driver App  |
| `driver:status:sync`        | Backend  | Driver                 | Sync status across sessions | ✅ Driver App  |
| `driver_online`             | Backend  | Dispatch, Owner        | Driver went online          | ✅ Backend     |
| `driver_offline`            | Backend  | Dispatch, Owner        | Driver went offline         | ✅ Backend     |
| `goOnline`                  | Driver   | Backend                | Driver starts shift         | ✅ Backend     |
| `goOffline`                 | Driver   | Backend                | Driver ends shift           | ✅ Backend     |

### **Location Tracking Events**

| Event Name             | Sender   | Receiver           | Purpose                 | Current Status |
| ---------------------- | -------- | ------------------ | ----------------------- | -------------- |
| `location_update`      | Driver   | Backend, Dispatch  | Live location tracking  | ✅ Backend     |
| `driverLocationUpdate` | Backend  | Dispatch, Customer | Forward driver location | ✅ Dispatch    |
| `trackJob`             | Customer | Backend            | Start tracking job      | ✅ Backend     |

### **Payment & Meter Events**

| Event Name          | Sender  | Receiver        | Purpose                   | Current Status |
| ------------------- | ------- | --------------- | ------------------------- | -------------- |
| `meter:started`     | Driver  | Dispatch, Owner | Meter started             | ❌ **MISSING** |
| `meter:update`      | Driver  | Dispatch        | Live meter updates        | ❌ **MISSING** |
| `meter:stopped`     | Driver  | Backend, Owner  | Meter stopped, final fare | ❌ **MISSING** |
| `payment:collected` | Driver  | Backend, Owner  | Payment received          | ❌ **MISSING** |
| `payment:verified`  | Backend | Driver, Owner   | Payment verified          | ❌ **MISSING** |

### **Emergency Events**

| Event Name               | Sender          | Receiver          | Purpose              | Current Status |
| ------------------------ | --------------- | ----------------- | -------------------- | -------------- |
| `emergency:trigger`      | Driver          | Backend, Dispatch | Emergency activated  | ✅ Driver App  |
| `emergency:response`     | Dispatch        | Driver            | Help on the way      | ✅ Driver App  |
| `emergency:cancelled`    | Driver/Dispatch | All               | Emergency resolved   | ✅ Driver App  |
| `emergency:nearby_alert` | Backend         | Nearby Drivers    | Alert nearby drivers | ✅ Driver App  |

### **Chat/Communication Events**

| Event Name          | Sender | Receiver | Purpose             | Current Status |
| ------------------- | ------ | -------- | ------------------- | -------------- |
| `chat:message`      | Any    | Any      | Send message        | ✅ Driver App  |
| `chat:typing_start` | Any    | Any      | User typing         | ✅ Driver App  |
| `chat:typing_stop`  | Any    | Any      | User stopped typing | ✅ Driver App  |
| `chat:message_read` | Any    | Any      | Message read        | ✅ Driver App  |

---

## 🔧 Required Implementations

### **1. Owner Panel - WebSocket Integration** ❌ CRITICAL

**File to Create**: `/Applications/A_B_TAXI/frontend/owner-panel/src/context/WebSocketContext.js`

```javascript
import React, {
  createContext,
  useContext,
  useEffect,
  useRef,
  useState,
} from "react";
import io from "socket.io-client";

export const WebSocketContext = createContext();

export const WebSocketProvider = ({ children }) => {
  const [socket, setSocket] = useState(null);
  const [connectionStatus, setConnectionStatus] = useState("disconnected");
  const socketRef = useRef(null);

  useEffect(() => {
    const token = localStorage.getItem("token");
    const user = JSON.parse(localStorage.getItem("user") || "{}");

    if (!token || !user.id) return;

    // Connect to dispatch namespace (owners have dispatch-like access)
    const newSocket = io(process.env.REACT_APP_API_URL + "/dispatch", {
      auth: { token },
      query: {
        userId: user.id,
        userType: "OWNER",
        companyId: user.companyId,
      },
    });

    newSocket.on("connect", () => {
      console.log("✅ Owner Panel WebSocket connected");
      setConnectionStatus("connected");

      // Authenticate
      newSocket.emit("authenticate", {
        userId: user.id,
        companyId: user.companyId,
        userType: "OWNER",
      });

      // Join company room
      newSocket.emit("joinCompany", user.companyId);
    });

    newSocket.on("disconnect", () => {
      console.log("❌ Owner Panel WebSocket disconnected");
      setConnectionStatus("disconnected");
    });

    // Job events
    newSocket.on("job_created", (data) => {
      console.log("📋 New job created:", data);
      // Update dashboard stats
      window.dispatchEvent(new CustomEvent("job:created", { detail: data }));
    });

    newSocket.on("job_assigned", (data) => {
      console.log("✅ Job assigned:", data);
      window.dispatchEvent(new CustomEvent("job:assigned", { detail: data }));
    });

    newSocket.on("job_completed", (data) => {
      console.log("🎉 Job completed:", data);
      window.dispatchEvent(new CustomEvent("job:completed", { detail: data }));
    });

    // Driver status events
    newSocket.on("driver_online", (data) => {
      console.log("👤 Driver online:", data);
      window.dispatchEvent(new CustomEvent("driver:online", { detail: data }));
    });

    newSocket.on("driver_offline", (data) => {
      console.log("👤 Driver offline:", data);
      window.dispatchEvent(new CustomEvent("driver:offline", { detail: data }));
    });

    newSocket.on("driver:status:update", (data) => {
      console.log("🔄 Driver status update:", data);
      window.dispatchEvent(
        new CustomEvent("driver:status:changed", { detail: data })
      );
    });

    // Location updates
    newSocket.on("driverLocationUpdate", (data) => {
      window.dispatchEvent(
        new CustomEvent("driver:location:update", { detail: data })
      );
    });

    // Payment events
    newSocket.on("payment:collected", (data) => {
      console.log("💰 Payment collected:", data);
      window.dispatchEvent(
        new CustomEvent("payment:collected", { detail: data })
      );
    });

    socketRef.current = newSocket;
    setSocket(newSocket);

    return () => {
      newSocket.disconnect();
    };
  }, []);

  const sendMessage = (event, data) => {
    if (socketRef.current?.connected) {
      socketRef.current.emit(event, data);
      return true;
    }
    return false;
  };

  return (
    <WebSocketContext.Provider
      value={{
        socket,
        connectionStatus,
        sendMessage,
        isConnected: connectionStatus === "connected",
      }}
    >
      {children}
    </WebSocketContext.Provider>
  );
};

export const useWebSocket = () => useContext(WebSocketContext);
```

**Integration in Owner Panel**:

```javascript
// File: /Applications/A_B_TAXI/frontend/owner-panel/src/App.js
import { WebSocketProvider } from "./context/WebSocketContext";

function App() {
  return (
    <AuthProvider>
      <WebSocketProvider>{/* Rest of app */}</WebSocketProvider>
    </AuthProvider>
  );
}
```

---

### **2. Backend - Enhanced Event Forwarding** ⚠️ NEEDS UPDATE

**File to Update**: `/Applications/A_B_TAXI/backend/server.js`

Add comprehensive event forwarding:

```javascript
// Driver namespace enhancements
driverNamespace.on("connection", (socket) => {
  console.log("Driver connected:", socket.id);

  // ... existing code ...

  // METER EVENTS - Forward to dispatch & owner
  socket.on("meter:started", (data) => {
    console.log("📊 Meter started:", data);

    // Forward to dispatch
    dispatchNamespace.to(`dispatch_${socket.companyId}`).emit("meter:started", {
      ...data,
      driverId: socket.userId,
      timestamp: new Date(),
    });

    // Forward to owner panel
    dispatchNamespace.to(`company_${socket.companyId}`).emit("meter:started", {
      ...data,
      driverId: socket.userId,
    });
  });

  socket.on("meter:update", (data) => {
    // Real-time meter updates (every few seconds, not every second to reduce load)
    dispatchNamespace.to(`dispatch_${socket.companyId}`).emit("meter:update", {
      ...data,
      driverId: socket.userId,
    });
  });

  socket.on("meter:stopped", async (data) => {
    console.log("🛑 Meter stopped:", data);

    // Save final meter data to database
    try {
      await prisma.tripMeter.create({
        data: {
          jobId: data.jobId,
          driverId: socket.userId,
          totalFare: data.totalFare,
          distanceTraveled: data.distanceTraveled,
          elapsedTime: data.elapsedTime,
          waitingTime: data.waitingTime,
          baseFare: data.baseFare,
          distanceFare: data.distanceFare,
          timeFare: data.timeFare,
          waitingFare: data.waitingFare,
          surcharge: data.surcharge,
          startTime: new Date(data.startTime),
          endTime: new Date(data.endTime),
        },
      });

      // Forward to all interested parties
      dispatchNamespace
        .to(`dispatch_${socket.companyId}`)
        .emit("meter:stopped", {
          ...data,
          driverId: socket.userId,
        });

      dispatchNamespace
        .to(`company_${socket.companyId}`)
        .emit("meter:stopped", {
          ...data,
          driverId: socket.userId,
        });

      customerNamespace.to(`job_${data.jobId}`).emit("meter:stopped", {
        jobId: data.jobId,
        totalFare: data.totalFare,
      });
    } catch (error) {
      console.error("Error saving meter data:", error);
      socket.emit("error", { message: "Failed to save meter data" });
    }
  });

  // PAYMENT EVENTS
  socket.on("payment:collected", async (data) => {
    console.log("💰 Payment collected:", data);

    try {
      // Update job with payment info
      await prisma.job.update({
        where: { id: data.jobId },
        data: {
          paymentMethod: data.paymentMethod,
          paymentStatus: "COMPLETED",
          finalAmount: data.amount,
          paymentReceivedAt: new Date(),
        },
      });

      // Broadcast to all panels
      dispatchNamespace
        .to(`dispatch_${socket.companyId}`)
        .emit("payment:collected", {
          ...data,
          driverId: socket.userId,
          timestamp: new Date(),
        });

      dispatchNamespace
        .to(`company_${socket.companyId}`)
        .emit("payment:collected", {
          ...data,
          driverId: socket.userId,
        });

      customerNamespace.to(`job_${data.jobId}`).emit("payment:verified", {
        jobId: data.jobId,
        status: "completed",
      });

      socket.emit("payment:confirmed", { success: true });
    } catch (error) {
      console.error("Error processing payment:", error);
      socket.emit("payment:error", { message: "Failed to process payment" });
    }
  });

  // DRIVER STATUS - Enhanced forwarding
  socket.on("driver:status:update", (data) => {
    console.log("👤 Driver status update:", data);

    // Broadcast to dispatch
    dispatchNamespace
      .to(`dispatch_${socket.companyId}`)
      .emit("driver:status:update", {
        driverId: socket.userId,
        status: data.status,
        jobId: data.jobId,
        timestamp: data.timestamp,
      });

    // Broadcast to owner panel
    dispatchNamespace
      .to(`company_${socket.companyId}`)
      .emit("driver:status:update", {
        driverId: socket.userId,
        status: data.status,
      });
  });

  // JOB COMPLETION - Enhanced
  socket.on("job:completed", async (data) => {
    console.log("🎉 Job completed:", data);

    try {
      const completedJob = await prisma.job.update({
        where: { id: data.jobId },
        data: {
          status: "COMPLETED",
          completedAt: new Date(),
          finalAmount: data.totalAmount,
          meterData: data.meterData,
        },
        include: {
          driver: {
            select: {
              id: true,
              firstName: true,
              lastName: true,
            },
          },
          passenger: {
            select: {
              id: true,
              firstName: true,
              lastName: true,
            },
          },
        },
      });

      // Notify all parties
      dispatchNamespace
        .to(`dispatch_${socket.companyId}`)
        .emit("job_completed", completedJob);
      dispatchNamespace
        .to(`company_${socket.companyId}`)
        .emit("job_completed", completedJob);
      customerNamespace.to(`job_${data.jobId}`).emit("job_completed", {
        jobId: data.jobId,
        totalAmount: data.totalAmount,
        driver: completedJob.driver,
      });

      socket.emit("job:completed:confirmed", { success: true });
    } catch (error) {
      console.error("Error completing job:", error);
      socket.emit("error", { message: "Failed to complete job" });
    }
  });
});

// Dispatch namespace - Enhanced status requests
dispatchNamespace.on("connection", (socket) => {
  // ... existing code ...

  // Request driver status
  socket.on("request:driver:status", (data) => {
    console.log("📡 Requesting driver status:", data.driverId);

    // Forward request to specific driver
    driverNamespace
      .to(`driver_${data.driverId}`)
      .emit("dispatcher:request:status", {
        requestId: data.requestId,
        dispatcherId: socket.userId,
      });
  });

  // Request all online drivers
  socket.on("request:online:drivers", async () => {
    try {
      const onlineDrivers = await prisma.shift.findMany({
        where: {
          endTime: null,
          status: "ONLINE",
          companyId: socket.companyId,
        },
        include: {
          driver: {
            select: {
              id: true,
              firstName: true,
              lastName: true,
              phone: true,
              status: true,
            },
          },
        },
      });

      socket.emit("online:drivers:list", onlineDrivers);
    } catch (error) {
      socket.emit("error", { message: "Failed to fetch online drivers" });
    }
  });
});
```

---

### **3. Driver App - Enhanced Payment Events** ⚠️ NEEDS UPDATE

**File to Update**: `/Applications/A_B_TAXI/DriverAppTemp/src/context/WebSocketContext.js`

Add payment event emissions:

```javascript
// Add to setupSocketListeners function

socket.on("payment:confirmed", (data) => {
  console.log("✅ Payment confirmed by backend:", data);
  // Update local job state
});

socket.on("payment:error", (error) => {
  console.error("❌ Payment error:", error);
  showErrorToast("Payment Error", error.message);
});
```

**File to Update**: `/Applications/A_B_TAXI/DriverAppTemp/src/screens/Main/PaymentCollectionScreen.js`

```javascript
const handlePaymentSubmit = async () => {
  try {
    // ... existing payment logic ...

    // Emit payment collected event
    sendMessage("payment:collected", {
      jobId: currentJob.id,
      amount: finalAmount,
      paymentMethod: selectedPaymentMethod,
      meterData: meterData,
      timestamp: new Date().toISOString(),
    });

    // Wait for confirmation
    showSuccessToast("Payment Submitted", "Processing payment...");
  } catch (error) {
    showErrorToast("Payment Failed", error.message);
  }
};
```

---

### **4. Dispatch System - Real-Time Dashboard** ⚠️ NEEDS CHECK

Need to verify if Dispatch System is separate from Super Admin Panel.

**If separate**, create similar WebSocket integration as Owner Panel.

---

### **5. Website (Passenger Tracking)** ⚠️ NEEDS CHECK

**File to Create**: `/Applications/A_B_TAXI/frontend/website/src/lib/socket.ts`

```typescript
import { io, Socket } from "socket.io-client";

let socket: Socket | null = null;

export const connectSocket = (token: string, userId: string) => {
  if (socket?.connected) return socket;

  socket = io(process.env.NEXT_PUBLIC_API_URL + "/customer", {
    auth: { token },
    query: { userId, userType: "PASSENGER" },
  });

  socket.on("connect", () => {
    console.log("✅ Passenger WebSocket connected");
  });

  return socket;
};

export const trackJob = (jobId: string) => {
  if (!socket?.connected) {
    console.warn("Socket not connected");
    return;
  }

  socket.emit("trackJob", jobId);

  // Listen for updates
  socket.on("driverLocationUpdate", (data) => {
    // Update map with driver location
  });

  socket.on("job_updated", (data) => {
    // Update job status
  });

  socket.on("job_completed", (data) => {
    // Show completion screen
  });

  socket.on("meter:stopped", (data) => {
    // Show final fare
  });
};

export const disconnectSocket = () => {
  socket?.disconnect();
  socket = null;
};
```

---

## 🧪 Testing Cross-Application Sync

### **Test Scenario 1: Complete Job Lifecycle**

1. **Admin Panel**: Create new job

   - ✅ Dispatch sees job in real-time
   - ✅ Owner Panel sees new job
   - ✅ Website (passenger) sees booking confirmed

2. **Dispatch**: Assign job to driver

   - ✅ Driver App receives job offer
   - ✅ Owner Panel sees assignment
   - ✅ Admin Panel updates status

3. **Driver App**: Accept job

   - ✅ Dispatch sees acceptance
   - ✅ Owner Panel updates
   - ✅ Passenger sees driver assigned
   - ✅ Driver status → BUSY

4. **Driver App**: Start trip & meter

   - ✅ Dispatch sees meter started
   - ✅ Owner Panel tracks live meter
   - ✅ Passenger sees trip started

5. **Driver App**: Complete trip

   - ✅ Meter stops, final fare calculated
   - ✅ All panels see completion
   - ✅ Passenger sees final fare

6. **Driver App**: Collect payment
   - ✅ Owner Panel updates earnings
   - ✅ Admin Panel updates reports
   - ✅ Driver status → AVAILABLE

### **Test Scenario 2: Driver Status Management**

1. Driver goes AWAY

   - ✅ Dispatch can't assign jobs
   - ✅ Owner Panel sees AWAY status
   - ✅ Job offers auto-rejected

2. Driver goes BUSY (on trip)

   - ✅ All panels show BUSY
   - ✅ No new job offers sent
   - ✅ Dispatch filters out busy drivers

3. Driver completes trip
   - ✅ Status → AVAILABLE
   - ✅ All panels update
   - ✅ Driver can receive new offers

---

## 📊 Implementation Checklist

### **Phase 1: Critical Sync (Priority 1)**

- [ ] Create Owner Panel WebSocketContext
- [ ] Add Owner Panel to App.js providers
- [ ] Update backend with meter event forwarding
- [ ] Update backend with payment event handling
- [ ] Test job lifecycle sync across all panels

### **Phase 2: Enhanced Features (Priority 2)**

- [ ] Add Driver App payment event emission
- [ ] Create PaymentCollectionScreen WebSocket integration
- [ ] Verify Dispatch System WebSocket (if separate)
- [ ] Add real-time driver location to Owner Panel dashboard

### **Phase 3: Website Integration (Priority 3)**

- [ ] Create Website socket.ts for passenger tracking
- [ ] Add live driver location on passenger booking page
- [ ] Add live meter display for passenger
- [ ] Add trip completion notification

### **Phase 4: Testing & Validation**

- [ ] End-to-end test: Admin → Dispatch → Driver → Owner sync
- [ ] Test driver status transitions across all panels
- [ ] Test meter data sync
- [ ] Test payment sync
- [ ] Test reconnection scenarios
- [ ] Load test with multiple simultaneous connections

---

## 🔍 Current Status Summary

### ✅ **Fully Implemented**

- Driver App WebSocket (complete with status, jobs, emergency)
- Backend driver namespace (basic job events)
- Super Admin Dispatch Dashboard (partial)
- Emergency system (full)
- Chat system (full)

### ⚠️ **Partially Implemented**

- Backend event forwarding (needs meter & payment events)
- Super Admin Panel (needs real-time updates)
- Driver status broadcast (needs all panel receivers)

### ❌ **Not Implemented**

- Owner Panel WebSocket context
- Meter event forwarding
- Payment event forwarding
- Website passenger tracking WebSocket
- Cross-panel real-time synchronization

---

## 🎯 Next Action Items

1. **IMMEDIATE**: Check if Owner Panel has WebSocket
2. **URGENT**: Add meter/payment events to backend
3. **HIGH**: Create Owner Panel WebSocketContext
4. **MEDIUM**: Verify Dispatch System setup
5. **LOW**: Add Website passenger tracking

---

**Last Updated**: October 10, 2025  
**Status**: In Progress - 60% Complete
