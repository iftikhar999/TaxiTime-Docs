# Smart Tariff Time Rules & Driver Filtering Implementation

## ✅ Phase 1: Backend - COMPLETED

### 1. Database Schema Updates (`/backend/prisma/schema.prisma`)

Added time-based fields to the `tariffs` model:

- `daysOfWeek`: Array of days (MONDAY, TUESDAY, etc.)
- `startTime`: Start time in HH:MM format (24-hour)
- `endTime`: End time in HH:MM format (24-hour)
- `timeSlotType`: ALL_DAY | DAY_TIME | NIGHT_TIME | CUSTOM
- `priority`: Integer for tariff precedence (higher = preferred)

**Migration needed**: Run `npx prisma migrate dev --name add_tariff_time_rules`

### 2. Tariff Matching Utility (`/backend/utils/tariffMatcher.js`)

Created smart tariff auto-selection logic with:

- Day of week matching
- Time range validation (supports overnight ranges)
- Time slot type evaluation (ALL_DAY, DAY_TIME, NIGHT_TIME, CUSTOM)
- Priority-based sorting
- Specificity ranking

**Main Function**: `findBestMatchingTariff(tariffs, options)`

### 3. API Endpoints (`/backend/routes/owner-tariffs-v2.js`)

**New Endpoint**:

- `GET /api/owner/tariffs/auto-select/best?zoneId=xxx` - Auto-selects best matching tariff

**Updated Endpoints**:

- `POST /api/owner/tariffs` - Now accepts time-based fields
- `PUT /api/owner/tariffs/:id` - Supports updating time rules

## 🚧 Phase 2: Owner Panel UI - NEXT STEPS

### Required Changes in Owner Panel

1. **Update Tariff Form Component** (`owner-panel/src/pages/Settings.js` or create new tariff management page):

Add fields for:

```javascript
// Days of Week Selector
<CheckboxGroup>
  {["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY"].map(day => (
    <Checkbox key={day} value={day}>{day}</Checkbox>
  ))}
</CheckboxGroup>

// Time Slot Type
<RadioGroup>
  <Radio value="ALL_DAY">All Day (24/7)</Radio>
  <Radio value="DAY_TIME">Day Time (6 AM - 6 PM)</Radio>
  <Radio value="NIGHT_TIME">Night Time (6 PM - 6 AM)</Radio>
  <Radio value="CUSTOM">Custom Time Range</Radio>
</RadioGroup>

// Custom Time Range (shown when timeSlotType === 'CUSTOM')
<TimeInput label="Start Time" format="HH:mm" />
<TimeInput label="End Time" format="HH:mm" />

// Priority
<NumberInput label="Priority" min={0} defaultValue={0} />
```

2. **Display Time Rules in Tariff List**:

```javascript
{
  tariff.timeSlotType && (
    <Badge>
      {tariff.timeSlotType === "CUSTOM"
        ? `${tariff.startTime} - ${tariff.endTime}`
        : tariff.timeSlotType}
    </Badge>
  );
}
{
  tariff.daysOfWeek?.length > 0 && <Text>{tariff.daysOfWeek.join(", ")}</Text>;
}
```

## 🎯 Phase 3: Dispatch Smart Selection - TO BE IMPLEMENTED

### 1. Smart Driver Filtering (`dispatch/src/components/jobs/JobComposerComplete.tsx`)

**Logic**:

```javascript
const filteredDrivers = useMemo(() => {
  let result = drivers.filter((d) => d.status === "AVAILABLE");

  if (driverAssignment === "manual" && selectedVehicleType) {
    // Manual: Filter by vehicle type
    result = result.filter((d) => d.vehicleType === selectedVehicleType);
  } else if (driverAssignment === "auto" && pickupZoneId) {
    // Auto: Filter by pickup zone
    result = result.filter((d) => d.currentZoneId === pickupZoneId);
  }

  return result;
}, [drivers, driverAssignment, selectedVehicleType, pickupZoneId]);
```

### 2. Auto Tariff Selection

**API Call**:

```javascript
// When pickup location is selected
useEffect(() => {
  if (pickupZoneId && !manualTariffSelection) {
    fetch(`/api/owner/tariffs/auto-select/best?zoneId=${pickupZoneId}`)
      .then((res) => res.json())
      .then((data) => {
        if (data.success && data.data) {
          setFormData((prev) => ({
            ...prev,
            tariffId: data.data.id,
            autoSelectedTariff: true,
          }));
        }
      });
  }
}, [pickupZoneId]);
```

## 📋 Implementation Checklist

### Backend ✅

- [x] Add time fields to Prisma schema
- [x] Create tariff matcher utility
- [x] Add auto-select endpoint
- [x] Update POST/PUT endpoints

### Owner Panel 🚧

- [ ] Add days of week selector
- [ ] Add time slot type selector
- [ ] Add custom time range inputs
- [ ] Add priority field
- [ ] Update tariff list to display time rules
- [ ] Test tariff creation with time rules

### Dispatch Panel 📝

- [ ] Implement smart driver filtering by vehicle type (manual)
- [ ] Implement smart driver filtering by zone (auto)
- [ ] Integrate auto-tariff selection API
- [ ] Add UI indicator for auto-selected tariff
- [ ] Allow manual override of auto-selected tariff

## 🧪 Testing Scenarios

### Tariff Time Rules

1. Create tariff for weekdays only (Mon-Fri)
2. Create tariff for weekends (Sat-Sun)
3. Create day-time tariff (6 AM - 6 PM)
4. Create night-time tariff (6 PM - 6 AM)
5. Create custom time range (e.g., peak hours 8 AM - 10 AM)
6. Test priority when multiple tariffs match

### Driver Filtering

1. Select manual + vehicle type → Only drivers with that vehicle
2. Select auto → All available drivers in pickup zone
3. Test when no drivers match criteria

## 📊 Time Slot Type Examples

| Type       | Description          | Hours         |
| ---------- | -------------------- | ------------- |
| ALL_DAY    | 24/7 availability    | Any time      |
| DAY_TIME   | Daytime operations   | 06:00 - 18:00 |
| NIGHT_TIME | Nighttime operations | 18:00 - 06:00 |
| CUSTOM     | Specific hours       | As configured |

## 🎯 Priority System

Higher priority number = preferred when multiple tariffs match

Example:

- Standard Tariff: priority 0
- Peak Hour Tariff: priority 10
- Weekend Tariff: priority 5

If both Weekend and Peak Hour tariffs match → Peak Hour wins (10 > 5)

## 🔄 Next Steps

1. **Run Migration**:

```bash
cd /Applications/A_B_TAXI/backend
npx prisma migrate dev --name add_tariff_time_rules
npx prisma generate
```

2. **Test Auto-Select Endpoint**:

```bash
curl -H "Authorization: Bearer YOUR_TOKEN" \
  "http://localhost:5001/api/owner/tariffs/auto-select/best?zoneId=ZONE_ID"
```

3. **Update Owner Panel** - Add UI components for time rules

4. **Update Dispatch** - Implement smart filtering and auto-selection

---

**Status**: Backend implementation complete. Ready for Owner Panel UI and Dispatch integration.
