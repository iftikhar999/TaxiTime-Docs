# Vehicle SVG Icon Upload and Display Implementation

## Overview
This document describes the implementation of SVG icon upload functionality for vehicle types in the A_B_TAXI system. The feature allows super admins to upload custom SVG icons for different vehicle types, which are then displayed in the owner panel's fleet management interface.

## Implementation Date
October 27, 2025

## Components Modified

### Backend (`/backend`)

#### 1. Master Data Routes (`/routes/master-data.js`)
**Changes:**
- Added `multer` middleware for handling SVG file uploads
- Configured storage to save icons in `/shared/assets/vehicle-icons/`
- File validation to accept only SVG files (max 1MB)
- Updated CRUD operations for `VehicleTypeMaster`:
  - `POST /api/admin/master-data/vehicleTypes/upload-icon` - Upload SVG icon
  - `DELETE /api/admin/master-data/vehicleTypes/delete-icon/:filename` - Delete icon file
  - Updated create/update/delete endpoints to handle icon field

**Key Features:**
- Automatic filename sanitization (lowercase, timestamp prefix)
- SVG mime-type validation
- File size limit (1MB)
- Error handling for missing files and disk operations

#### 2. Static File Serving (`/server.js`)
**Existing Configuration:**
```javascript
app.use('/shared/assets/vehicle-icons', express.static(path.join(__dirname, 'shared/assets/vehicle-icons')));
```
- Already configured on line 69 of server.js
- Serves SVG files publicly at `/shared/assets/vehicle-icons/` endpoint

### Frontend - Super Admin (`/frontend/super-admin`)

#### 1. API Services (`/src/services/api/masterData.js`)
**New Functions:**
```javascript
uploadVehicleIcon(file)     // Upload SVG icon with multipart/form-data
deleteVehicleIcon(filename) // Delete icon file
```

#### 2. Master Entries Page (`/src/pages/MasterEntries.js`)
**Changes:**
- Added SVG upload UI for vehicle types
- Icon preview with remove functionality
- Upload button with loading state
- Display vehicle icons in the table list
- Form validation for SVG files

**Features:**
- Real-time icon preview
- Drag-and-drop support via file input
- Visual feedback during upload
- Icon display in vehicle type list with fallback handling

### Frontend - Owner Panel (`/frontend/owner-panel`)

#### 1. API Services (`/src/services/api.js`)
**New Function:**
```javascript
fleetAPI.getVehicleTypes() // Fetch vehicle types with icons
```

#### 2. Fleet Management Page (`/src/pages/Fleet.js`)
**Changes:**
- Fetch vehicle types on component mount
- Helper function `getVehicleTypeIcon()` to match vehicle types with icons
- Display vehicle SVG icons in the fleet table
- Fallback to default truck icon if no custom icon exists

**Features:**
- Dynamic icon loading based on vehicle type
- Graceful fallback handling
- Error handling for missing/broken icons
- Responsive icon display with proper sizing

## Database Schema

### VehicleTypeMaster Model
```prisma
model VehicleTypeMaster {
  id          String   @id @default(cuid())
  createdAt   DateTime @default(now())
  updatedAt   DateTime @updatedAt
  name        String   @unique
  code        String   @unique
  description String?
  capacity    Int      @default(4)
  icon        String?  // ← Path to SVG icon
  isActive    Boolean  @default(true)

  @@map("vehicle_types")
}
```

## API Endpoints

### Upload Icon
```
POST /api/admin/master-data/vehicleTypes/upload-icon
Content-Type: multipart/form-data

Body:
  icon: <SVG file>

Response:
{
  "success": true,
  "message": "Icon uploaded successfully",
  "data": {
    "filename": "1730123456-sedan.svg",
    "path": "/shared/assets/vehicle-icons/1730123456-sedan.svg",
    "url": "/shared/assets/vehicle-icons/1730123456-sedan.svg"
  }
}
```

### Delete Icon
```
DELETE /api/admin/master-data/vehicleTypes/delete-icon/:filename

Response:
{
  "success": true,
  "message": "Icon deleted successfully"
}
```

### Get Vehicle Types
```
GET /api/admin/master-data/vehicleTypes?limit=100

Response:
{
  "success": true,
  "data": [
    {
      "id": "clxxx...",
      "name": "Sedan",
      "code": "SEDAN",
      "description": "Standard sedan vehicle",
      "capacity": 4,
      "icon": "/shared/assets/vehicle-icons/1730123456-sedan.svg",
      "isActive": true
    }
  ],
  "pagination": {...}
}
```

## File Structure

```
backend/
├── shared/
│   └── assets/
│       └── vehicle-icons/
│           ├── motorcycle.svg
│           ├── sedan.svg
│           ├── suv.svg
│           └── van.svg
├── routes/
│   └── master-data.js (updated)
└── server.js (already configured)

frontend/super-admin/
└── src/
    ├── pages/
    │   └── MasterEntries.js (updated)
    └── services/
        └── api/
            └── masterData.js (updated)

frontend/owner-panel/
└── src/
    ├── pages/
    │   └── Fleet.js (updated)
    └── services/
        └── api.js (updated)
```

## Usage Flow

### 1. Super Admin - Upload Icon
1. Navigate to Super Admin → Master Entries → Vehicle Types
2. Click "Add New" or "Edit" on existing vehicle type
3. Fill in vehicle type details (Name, Code, Description, Capacity)
4. Click "Upload SVG Icon" button
5. Select an SVG file (max 1MB)
6. Preview the icon before saving
7. Save the vehicle type

### 2. Owner Panel - View Icons
1. Navigate to Owner Panel → Fleet Management
2. Vehicle icons are automatically displayed next to each vehicle
3. Icons match the vehicle's type (SEDAN, SUV, VAN, etc.)
4. If no custom icon exists, a default truck icon is shown

## Existing SVG Icons

The following default icons are available:
- `motorcycle.svg` - Motorcycle icon
- `sedan.svg` - Sedan car icon
- `suv.svg` - SUV icon
- `van.svg` - Van icon

## Technical Considerations

### Security
- File type validation (SVG only)
- File size limit (1MB max)
- Filename sanitization to prevent path traversal
- Authenticated endpoints (super admin only)

### Performance
- Icons are served as static files (fast delivery)
- Lazy loading in frontend
- Error boundaries for broken images
- Caching via browser

### User Experience
- Visual preview before saving
- Drag-and-drop support
- Loading states during upload
- Clear error messages
- Graceful fallbacks

## Future Enhancements

1. **Icon Library**: Pre-built icon gallery for quick selection
2. **Bulk Upload**: Upload multiple icons at once
3. **Icon Editor**: Basic SVG editing capabilities
4. **Color Customization**: Allow admins to customize icon colors
5. **Icon Validation**: More strict SVG validation (sanitization)
6. **CDN Integration**: Serve icons from CDN for better performance
7. **Version Control**: Track icon changes and maintain history

## Integration with Dispatch System

The cursor project overview document shows that the dispatch system already has a `createVehicleIconConfig` utility at:
- `frontend/dispatch/src/utils/vehicleIcons.ts`

This utility can be updated to use the uploaded SVG icons from the database instead of hardcoded paths.

**Example integration:**
```typescript
// Before
const vehicleIconConfig = {
  iconUrl: '/static/icons/sedan.svg'  // Hardcoded
};

// After
const vehicleIconConfig = {
  iconUrl: `${API_URL}${vehicleType.icon}`  // Dynamic from DB
};
```

## Testing Checklist

- [x] Upload SVG icon in super admin
- [x] Preview icon before saving
- [x] Remove uploaded icon
- [x] Save vehicle type with icon
- [x] Display icon in super admin table
- [x] Fetch vehicle types in owner panel
- [x] Display vehicle icons in fleet table
- [x] Fallback to default icon when missing
- [x] Handle SVG loading errors
- [ ] Test with various SVG files
- [ ] Test file size validation
- [ ] Test file type validation
- [ ] Test with existing vehicle data

## Dependencies

### Backend
- `multer@1.4.5-lts.2` - Already installed ✓
- `express` - Already installed ✓
- `@prisma/client` - Already installed ✓

### Frontend
- `react@19` - Already installed ✓
- `lucide-react` - Already installed ✓
- `react-hot-toast` - Already installed ✓
- `axios` - Already installed ✓

## Environment Variables

No new environment variables required. The implementation uses:
- `REACT_APP_API_URL` - Existing variable for API base URL

## Deployment Notes

1. Ensure `/backend/shared/assets/vehicle-icons/` directory exists and has write permissions
2. Verify static file serving is enabled in production
3. Configure appropriate CORS settings for file uploads
4. Consider CDN integration for production environments
5. Set up proper backup for uploaded icons

## Support

For questions or issues related to this implementation, refer to:
- Backend routes: `/backend/routes/master-data.js`
- Super admin UI: `/frontend/super-admin/src/pages/MasterEntries.js`
- Owner panel UI: `/frontend/owner-panel/src/pages/Fleet.js`

## Related Documentation
- `cursor_project_overview_before_starting.md` - Project overview
- `backend/prisma/schema.prisma` - Database schema
- `backend/shared/assets/vehicle-icons/` - Default icons directory

