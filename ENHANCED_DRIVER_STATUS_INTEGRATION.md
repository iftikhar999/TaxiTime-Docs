# Enhanced Driver Status System - Integration Guide

## 🚀 Overview

The Enhanced Driver Status System provides comprehensive real-time driver status management with 5 distinct statuses and automatic transitions based on job progress. This system uses Socket.io for real-time communication between drivers, dispatch, and owner panels.

## 📋 Features

### Driver Statuses

- **AVAILABLE**: Driver ready to receive jobs
- **ROGER**: Job accepted, transitioning to pickup
- **BUSY**: Job in progress with meter running
- **AWAY**: Temporarily unavailable (manual)
- **OFFLINE**: Not on shift

### Real-time Updates

- ✅ Driver location tracking with movement detection
- ✅ Automatic status transitions based on job progress
- ✅ Queue position management
- ✅ Socket-based real-time communication
- ✅ Job metrics and progress tracking

## 🏗️ Architecture

```
Mobile App (React Native)
    ↓ Socket.io
Backend Server (Node.js)
    ↓ Prisma ORM
PostgreSQL Database
    ↑ Socket Broadcasting
Owner Panel & Dispatch (React.js)
```

## 📁 File Structure

```
📱 Mobile App (/mobile/driver-app-v1/src/)
├── types/enhancedDriverStatus.ts       # Type definitions
├── services/enhancedDriverStatusManager.ts  # Core service
├── hooks/useEnhancedDriverStatus.ts    # React hook
└── components/EnhancedDriverStatusComponent.tsx  # UI component

🖥️ Backend (/backend/)
├── socket-handlers/enhancedDriverStatusHandlers.js  # Socket handlers
└── server.js  # Integration with existing server

🌐 Owner Panel (/frontend/owner-panel/)
└── (receives real-time updates via socket)
```

## ⚡ Quick Integration

### 1. Mobile App Integration

```tsx
// In your main driver screen
import { useEnhancedDriverStatus } from "../hooks/useEnhancedDriverStatus";

const DriverHomeScreen = () => {
  const { currentStatus, updateStatus, startShift, endShift, queuePosition } =
    useEnhancedDriverStatus({
      driverId: "driver-123",
      companyId: "company-456",
      token: "auth-token",
    });

  return (
    <View>
      <Text>Status: {currentStatus}</Text>
      <Text>Queue Position: {queuePosition}</Text>
      {/* Your existing UI */}
    </View>
  );
};
```

### 2. Backend Integration

The enhanced handlers are already integrated into `server.js`. When a driver authenticates, the enhanced status handlers are automatically initialized:

```javascript
socket.on("authenticate", (data) => {
  socket.userId = data.userId;
  socket.companyId = data.companyId;
  socket.join(`driver_${data.userId}`);
  socket.join(`company:${data.companyId}`);

  // Enhanced handlers automatically initialized
  enhancedDriverStatusHandlers(io, socket, data.userId, data.companyId);
});
```

### 3. Owner Panel Integration

The owner panel will receive real-time updates via the existing socket namespace:

```javascript
// In owner panel socket handlers
socket.on("driver:status:updated", (payload) => {
  console.log("Driver status changed:", payload);
  // Update UI with new status
});

socket.on("driver:location:realtime", (payload) => {
  console.log("Driver location updated:", payload);
  // Update map markers
});
```

## 🔄 Status Transition Flow

```
OFFLINE ──start shift──→ AVAILABLE
    ↑                        ↓
end shift              job assigned
    │                        ↓
    └──────────────────── ROGER
                            ↓
                      job started
                            ↓
                          BUSY
                            ↓
                      job completed
                            ↓
                        AVAILABLE
```

## 📡 Socket Events

### From Driver App

- `driver:status:update` - Manual status change
- `driver:location:update` - Real-time location
- `driver:job:progress` - Job progress updates
- `driver:shift:start` - Start shift
- `driver:shift:end` - End shift

### To Driver App

- `server:status:confirmed` - Status update confirmation
- `server:queue:position` - Queue position updates
- `driver:zone:updated` - Zone entry/exit notifications
- `job:assigned` - New job assignments

### To Owner Panel & Dispatch

- `driver:status:updated` - Real-time status changes
- `driver:location:realtime` - Location updates
- `job:progress:updated` - Job progress updates

## 🎛️ Configuration

### Environment Variables

```bash
# Add to backend .env
FRONTEND_URLS=http://localhost:3008,http://localhost:3009
ALLOWED_ORIGINS=http://localhost:3008,http://localhost:3009
```

### Database Schema

The system uses existing Prisma models:

- `Driver` - Enhanced with status and location fields
- `Job` - Job progress tracking
- `DriverQueue` - Queue management
- `Shift` - Shift tracking

## 🔧 Customization

### Adding New Statuses

1. Update `EnhancedDriverStatus` enum in types
2. Add status transitions in service manager
3. Update backend handlers
4. Add UI representation

### Custom Job Progress

1. Extend `JobProgressStatus` enum
2. Update automatic status mapping
3. Add business logic in handlers

## 🐛 Troubleshooting

### Common Issues

1. **Socket Connection Fails**

   - Check CORS configuration
   - Verify authentication flow
   - Check network connectivity

2. **Status Updates Not Broadcasting**

   - Verify socket room membership
   - Check namespace configuration
   - Review event handler registration

3. **TypeScript Errors**
   - Ensure proper type imports
   - Match enum values exactly
   - Check property names in interfaces

### Debug Mode

Enable debug logging in development:

```tsx
// In component
{
  __DEV__ && (
    <View style={styles.debugContainer}>
      <Text>Driver ID: {driverId}</Text>
      <Text>Status: {currentStatus}</Text>
      <Text>Connected: {isConnected}</Text>
    </View>
  );
}
```

## 📊 Performance Considerations

- Location updates throttled to 5-second intervals
- Socket events use efficient room-based broadcasting
- Database updates batched where possible
- Automatic cleanup on component unmount

## 🚀 Next Steps

1. **Testing**: Test all status transitions thoroughly
2. **Monitoring**: Add logging and analytics
3. **Optimization**: Fine-tune update intervals
4. **Extensions**: Add more real-time features

## 📞 Support

For integration support or questions:

- Check existing socket handlers in `server.js`
- Review type definitions for proper usage
- Test with the provided component example
- Monitor console logs for connection issues

---

✅ **System Status**: Ready for production use
🔄 **Last Updated**: Real-time driver status system v1.0
📱 **Compatibility**: React Native + Node.js + Socket.io
