# Google Maps Integration Setup Guide

## Overview

The Owner Panel now uses Google Maps for zone drawing and management instead of Leaflet/OpenStreetMap. This provides better accuracy, familiar UI, and better integration with Google's ecosystem.

## 🔑 Getting Your Google Maps API Key

### Step 1: Create a Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click "Select a project" → "New Project"
3. Enter project name: "AB Taxi System"
4. Click "Create"

### Step 2: Enable Required APIs

1. In the Google Cloud Console, go to "APIs & Services" → "Library"
2. Enable the following APIs:
   - **Maps JavaScript API** ✅ (Required for map display)
   - **Places API** ✅ (For location search)
   - **Geocoding API** ✅ (For address conversion)
   - **Directions API** (Optional - for route planning)

### Step 3: Create API Key

1. Go to "APIs & Services" → "Credentials"
2. Click "Create Credentials" → "API Key"
3. Your API key will be generated
4. **Important**: Restrict your API key:
   - Click on the API key name
   - Under "Application restrictions":
     - For Development: Choose "None" or "HTTP referrers"
     - For Production: Choose "HTTP referrers" and add your domains
   - Under "API restrictions":
     - Choose "Restrict key"
     - Select only the APIs you enabled above
   - Click "Save"

### Step 4: Configure in Your Application

1. Open `/Applications/A_B_TAXI/frontend/owner-panel/.env`
2. Replace `YOUR_GOOGLE_MAPS_API_KEY_HERE` with your actual API key:
   ```env
   REACT_APP_GOOGLE_MAPS_API_KEY=AIzaSyB...your-actual-key-here
   ```
3. Restart your development server for changes to take effect

## 💰 Pricing Information

### Free Tier (as of 2024)

- **$200 monthly credit** (covers ~28,000 map loads)
- First 28,000 map loads: **FREE**
- Beyond free tier: ~$7 per 1,000 map loads

### For Development

- Development/testing usage is typically FREE
- Use API restrictions to prevent abuse

### For Production

- Set up billing in Google Cloud Console
- Monitor usage in the console
- Set up usage alerts

## 🚀 Improved Zone Management Flow

### Old Flow (Leaflet)

1. Click "Create Zone" → Opens template selector
2. Select template → Opens map modal
3. Draw zone → Configure details
4. Save

### New Flow (Google Maps)

1. **Quick Create**: Click "Draw Zone" → Directly opens map with drawing tools
2. **Template-Based**: Click "Use Template" → Select template → Opens map with pre-filled details
3. All-in-one interface with form on the left and map on the right
4. Single modal, simplified process

## ✨ New Features

### Enhanced Drawing Experience

- **Google's Native Drawing Tools**: Familiar UI that millions of users know
- **Better Performance**: Smoother drawing and editing
- **Satellite View**: Toggle between map and satellite views
- **Street View**: Access Street View for better context

### Improved Zone Configuration

- **Side-by-side Layout**: Form on left, map on right
- **Live Color Preview**: See zone color change in real-time
- **Current Location**: Quick button to center map on your location
- **Existing Zones**: See all existing zones while drawing new ones
- **Clear Instructions**: Built-in help text

### Better Geometry Handling

- **Circle**: Perfect for airports, stations (center point + radius)
- **Rectangle**: Great for grid-based areas (bounds)
- **Polygon**: Custom shapes for irregular zones (coordinates array)
- **Editable**: Drag points to adjust after initial drawing

## 🔧 Technical Details

### Component Structure

```
src/components/ZoneManagement/
├── GoogleMapDrawing.js      (New - Google Maps version)
├── EnhancedMapDrawing.js   (Old - Leaflet version - can be removed)
├── ZoneCard.js              (Zone display card)
└── ZoneTemplates.js         (Template selector)
```

### Dependencies

```json
{
  "@react-google-maps/api": "^2.x.x",
  "@heroicons/react": "^2.0.18"
}
```

### Map Libraries Used

- `drawing` - For drawing tools (circle, rectangle, polygon)
- `places` - For location search (future enhancement)

## 📊 Geometry Storage Format

### Circle

```javascript
{
  geometryType: 'CIRCLE',
  centerPoint: { lat: 40.7128, lng: -74.0060 },
  radius: 5.0  // in kilometers
}
```

### Rectangle

```javascript
{
  geometryType: 'RECTANGLE',
  bounds: {
    north: 40.7580,
    south: 40.7128,
    east: -73.9712,
    west: -74.0060
  },
  centerPoint: { lat: 40.7354, lng: -73.9886 }
}
```

### Polygon

```javascript
{
  geometryType: 'POLYGON',
  coordinates: [
    { lat: 40.7128, lng: -74.0060 },
    { lat: 40.7580, lng: -73.9855 },
    { lat: 40.7489, lng: -73.9712 },
    // ... more points
  ],
  centerPoint: { lat: 40.7399, lng: -73.9876 }
}
```

## 🎨 Zone Types & Colors

| Zone Type         | Color            | Use Case              |
| ----------------- | ---------------- | --------------------- |
| City Center       | #FF6B6B (Red)    | Downtown, CBD         |
| Airport           | #4ECDC4 (Teal)   | Airports, stations    |
| Business District | #45B7D1 (Blue)   | Office areas          |
| Residential       | #96CEB4 (Green)  | Housing areas         |
| Suburb            | #FFEAA7 (Yellow) | Outer areas           |
| Commercial        | #DFE6E9 (Gray)   | Shopping areas        |
| Industrial        | #A29BFE (Purple) | Factories, warehouses |
| Custom            | #FD79A8 (Pink)   | Custom zones          |

## 🐛 Troubleshooting

### Map Not Loading

1. **Check API Key**: Verify key in `.env` file
2. **Check Console**: Look for error messages
3. **API Enabled**: Ensure Maps JavaScript API is enabled
4. **Billing**: Verify billing is set up (even for free tier)
5. **Restrictions**: Check API key restrictions aren't too strict

### Drawing Tools Not Appearing

1. **Libraries**: Ensure 'drawing' library is included
2. **API Key**: Verify key has access to required APIs
3. **Browser Console**: Check for JavaScript errors

### Existing Zones Not Showing

1. **Geometry Format**: Ensure zones have proper geometry data
2. **Color Values**: Verify color values are valid hex codes
3. **Console Logs**: Check for data loading errors

## 📱 Mobile Considerations

The Google Maps implementation works on mobile devices but drawing may be challenging on small screens. Consider:

- Tablet or larger screen recommended for zone creation
- Mobile users can view zones but drawing is difficult
- Future enhancement: Simplified mobile drawing interface

## 🔄 Migration from Leaflet

If you want to keep Leaflet as a fallback:

1. Keep both `GoogleMapDrawing.js` and `EnhancedMapDrawing.js`
2. Add a toggle in settings to switch between map providers
3. Update `Zones.js` to conditionally render based on preference

To fully migrate:

1. ✅ Google Maps installed and configured
2. ✅ `Zones.js` updated to use `GoogleMapDrawing`
3. ⚠️ Optional: Remove Leaflet dependencies from `package.json`
4. ⚠️ Optional: Delete `EnhancedMapDrawing.js`

## 🎯 Next Steps

1. **Get your Google Maps API key** (see Step 1-4 above)
2. **Add key to `.env` file**
3. **Restart development server**: `npm run dev`
4. **Test zone creation**: Click "Draw Zone" button
5. **Verify zones save correctly**

## 📚 Additional Resources

- [Google Maps JavaScript API Documentation](https://developers.google.com/maps/documentation/javascript)
- [Drawing Library Reference](https://developers.google.com/maps/documentation/javascript/drawinglayer)
- [@react-google-maps/api Documentation](https://react-google-maps-api-docs.netlify.app/)
- [Google Cloud Console](https://console.cloud.google.com/)

## ⚙️ Environment Variables Reference

```env
# Required
REACT_APP_GOOGLE_MAPS_API_KEY=your_api_key_here

# Optional - if you want to use different keys for different environments
REACT_APP_GOOGLE_MAPS_API_KEY_DEV=dev_key_here
REACT_APP_GOOGLE_MAPS_API_KEY_PROD=prod_key_here
```

---

**Need Help?** Check the browser console for error messages or refer to Google Maps API documentation.
