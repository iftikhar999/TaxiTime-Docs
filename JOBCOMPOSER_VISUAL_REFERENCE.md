# JobComposer Enhanced - Visual Layout Reference

## 📐 Layout Structure

```
┌─────────────────────────────────────────────────────────┐
│  Create New Job                           [Clear]       │
│  Enter ride details and assign driver                   │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  🔍 SEARCH CUSTOMER                                      │
│  [Search by name or phone number________________]       │
│                                                          │
│  📅 SCHEDULE                                             │
│  [  Now  ] [Schedule Later]                             │
│  (If later selected)                                    │
│  [Date: 2025-01-16] [Time: 14:30]                      │
│                                                          │
│  📍 LOCATIONS                                            │
│  Pick-up Location          Drop-off Location            │
│  📍 [123 Main St____]      📍 [Destination_____]        │
│                                                          │
│  🚗 VEHICLE TYPE                                         │
│  [Sedan] [SUV] [Van] [Truck]                           │
│  (Grid of 4 buttons with icons)                         │
│                                                          │
│  👥 PASSENGERS & BAGGAGE                                 │
│  👥 Passengers              💼 Baggage                   │
│  [1 Passenger ▼]           [0 Bags ▼]                  │
│                                                          │
│  ♿ SPECIAL REQUIREMENTS                                 │
│  ☐ ♿ Wheelchair            ☐ 🚛 Towing                  │
│                                                          │
│  💰 ESTIMATION                                           │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐               │
│  │ 🕐 --    │ │ 📏 --    │ │ 💳 --    │               │
│  │ Est.time │ │ Est.dist │ │ Est.cost │               │
│  └──────────┘ └──────────┘ └──────────┘               │
│                                                          │
│  👤 CUSTOMER DETAILS                                     │
│  Name                      Phone                         │
│  👤 [John Doe_____]        📞 [+1234567890_]            │
│                                                          │
│  Special instructions:                                   │
│  [_______________________________________________]       │
│  [_______________________________________________]       │
│                                                          │
│  💳 PAYMENT & TARIFF                                     │
│  Payment Method            Tariff                        │
│  [Cash ▼]                  [Default tariff ▼]           │
│                                                          │
│  🚗 DRIVER ASSIGNMENT                                    │
│  [Auto-assign (recommended) ▼]                          │
│  System will automatically assign the best driver       │
│                                                          │
├─────────────────────────────────────────────────────────┤
│                                  [Cancel] [Create Job]  │
└─────────────────────────────────────────────────────────┘
```

---

## 🎨 Color Scheme

### **Light Theme**

- **Background**: `#ffffff` (white)
- **Borders**: `#e2e8f0` (slate-200)
- **Text Primary**: `#1e293b` (slate-900)
- **Text Secondary**: `#64748b` (slate-600)
- **Labels**: `#475569` (slate-700)
- **Placeholder**: `#94a3b8` (slate-400)

### **Interactive States**

- **Primary Button**: `#2563eb` (blue-600)
- **Primary Hover**: `#1d4ed8` (blue-700)
- **Secondary Button**: `#f1f5f9` (slate-100)
- **Secondary Hover**: `#e2e8f0` (slate-200)
- **Focus Ring**: `#3b82f6` (blue-500)

### **Status Colors**

- **Success**: `#10b981` (green-500)
- **Error**: `#ef4444` (red-500)
- **Warning**: `#f59e0b` (amber-500)
- **Info**: `#3b82f6` (blue-500)

### **Icons**

- **Pickup**: `#2563eb` (blue-600)
- **Dropoff**: `#10b981` (emerald-600)
- **Neutral**: `#64748b` (slate-600)

---

## 🔤 Typography

### **Heading**

- Font: System default
- Size: `16px` (text-base)
- Weight: `600` (font-semibold)
- Color: `#1e293b` (slate-900)

### **Subheading**

- Size: `12px` (text-xs)
- Weight: `400` (normal)
- Color: `#64748b` (slate-600)

### **Labels**

- Size: `11px` (text-[11px])
- Weight: `600` (font-semibold)
- Transform: `uppercase`
- Tracking: `wide`
- Color: `#475569` (slate-700)

### **Input Text**

- Size: `14px` (text-sm)
- Weight: `400` (normal)
- Color: `#1e293b` (slate-900)

### **Help Text**

- Size: `12px` (text-xs)
- Weight: `400` (normal)
- Color: `#64748b` (slate-600)

---

## 📏 Spacing

### **Sections**

- Vertical spacing: `1.5rem` (space-y-6)
- Internal padding: `1.5rem 1.5rem` (px-6 py-6)

### **Form Fields**

- Vertical spacing: `0.75rem` (space-y-3)
- Grid gap: `0.75rem` (gap-3)

### **Buttons**

- Padding: `0.5rem 1rem` (px-4 py-2)
- Gap between: `0.75rem` (gap-3)

### **Icons**

- Small: `14px` (w-3.5 h-3.5)
- Medium: `16px` (w-4 h-4)
- Large: `20px` (w-5 h-5)

---

## 🎯 Interactive Elements

### **Text Inputs**

```css
Border: 1px solid #e2e8f0
Radius: 0.375rem (rounded-md)
Padding: 0.5rem 0.75rem
Focus: border-blue-500 + ring-1 ring-blue-500
```

### **Select Dropdowns**

```css
Border: 1px solid #e2e8f0
Radius: 0.375rem
Padding: 0.5rem 0.75rem
Background: white
```

### **Buttons (Primary)**

```css
Background: #2563eb (blue-600)
Color: white
Radius: 0.375rem
Padding: 0.5rem 1rem
Font-weight: 600
Hover: bg-blue-700
```

### **Buttons (Secondary)**

```css
Background: #f1f5f9 (slate-100)
Color: #475569 (slate-700)
Border: 1px solid #e2e8f0
Radius: 0.375rem
Padding: 0.5rem 1rem
Hover: bg-slate-200
```

### **Toggle Buttons (Schedule)**

```css
Inactive:
  Background: #f1f5f9 (slate-100)
  Color: #475569 (slate-700)

Active:
  Background: #2563eb (blue-600)
  Color: white
```

### **Vehicle Type Buttons**

```css
Border: 1px solid #e2e8f0
Padding: 0.75rem
Flex-direction: column
Gap: 0.25rem

Active:
  Border: 1px solid #2563eb
  Background: #eff6ff (blue-50)
  Color: #2563eb (blue-600)
```

### **Checkboxes**

```css
Border: 1px solid #cbd5e1 (slate-300)
Radius: 0.25rem (rounded)
Size: 16px
```

---

## 📱 Responsive Behavior

### **Desktop (default)**

- 2-column grids for location, customer details, payment
- 4-column grid for vehicle types
- 3-column grid for estimations
- Full width sections

### **Tablet (768px - 1024px)**

- Maintains current layout
- May need to test and adjust

### **Mobile (<768px)**

- Stack all 2-column grids to single column
- Stack 4-column vehicle grid to 2x2
- Stack 3-column estimation to single column
- Full width everything

---

## 🖼️ Section Breakdown

### **1. Header** (Fixed at top)

- Background: `#f8fafc` (slate-50)
- Border-bottom: `1px solid #e2e8f0`
- Height: Auto-fit content
- Padding: `0.75rem 1.5rem`

### **2. Form Body** (Scrollable)

- Background: `#ffffff` (white)
- Padding: `1.25rem 1.5rem`
- Overflow-y: auto
- Flex: 1 (takes remaining height)

### **3. Footer** (Fixed at bottom)

- Background: `#ffffff` (white)
- Border-top: `1px solid #e2e8f0`
- Padding: `0.75rem 1.5rem`
- Justify-content: flex-end

---

## 🔀 State Transitions

### **Schedule Picker**

```
Default: "Now" selected (blue background)
On click "Schedule Later":
  - "Later" button becomes blue
  - "Now" button becomes gray
  - Date + Time inputs appear (fade in)
```

### **Vehicle Type Selector**

```
Default: "SEDAN" selected (blue border + background)
On click any type:
  - Previous selection returns to gray
  - New selection gets blue border + background
```

### **Special Requirements Checkboxes**

```
Default: Unchecked
On click:
  - Checkbox gets checkmark
  - State updates in form
```

### **Submit Button**

```
Default: "Create Job" (enabled, blue background)
On submit:
  - Text changes to "Creating..."
  - Button disabled (opacity 60%, cursor not-allowed)
  - Loading toast appears
On success:
  - Success toast appears
  - Form resets to defaults
On error:
  - Error toast appears
  - Button re-enables
```

---

## 🎬 Animation Guidelines

### **Toast Notifications**

```
Enter: Slide from right + fade in (200ms)
Exit: Fade out + slide to right (150ms)
Duration: 4000ms (4 seconds)
Position: top-right
```

### **Date/Time Inputs**

```
Appear: Fade in (200ms) when "Schedule Later" selected
Disappear: Fade out (150ms) when "Now" selected
```

### **Button Hovers**

```
Background color transition: 150ms ease
Border color transition: 150ms ease
```

### **Focus States**

```
Ring appearance: Instant (0ms)
Ring color: blue-500
Ring width: 1px
```

---

## 📊 Form Validation Visual Feedback

### **Valid State**

- Border: `#e2e8f0` (slate-200)
- No additional styling

### **Invalid State** (After attempted submit)

- Border: `#ef4444` (red-500)
- Ring: `1px solid #ef4444`
- Toast: Red error toast with message

### **Focused State**

- Border: `#3b82f6` (blue-500)
- Ring: `1px solid #3b82f6`
- Outline: none

---

## 🧩 Component Hierarchy

```
JobComposerEnhanced
  ├── header
  │   ├── div (title group)
  │   │   ├── h2 (title)
  │   │   └── p (subtitle)
  │   └── button (clear)
  │
  ├── form
  │   ├── section (customer search)
  │   ├── section (schedule picker)
  │   ├── section (locations)
  │   ├── section (vehicle & passengers)
  │   ├── section (special requirements)
  │   ├── section (estimation)
  │   ├── section (customer details)
  │   ├── section (payment & tariff)
  │   └── section (driver assignment)
  │
  └── footer
      ├── button (cancel)
      └── button (submit)
```

---

## 🎨 Icon Reference

| Field                   | Icon          | Library | Color       |
| ----------------------- | ------------- | ------- | ----------- |
| Customer Search         | Search        | Lucide  | slate-700   |
| Schedule                | Calendar      | Lucide  | slate-700   |
| Pickup                  | MapPin        | Lucide  | blue-600    |
| Dropoff                 | MapPin        | Lucide  | emerald-600 |
| Vehicle (Sedan/SUV/Van) | Car           | Lucide  | dynamic     |
| Vehicle (Truck)         | Truck         | Lucide  | dynamic     |
| Passengers              | Users         | Lucide  | slate-700   |
| Baggage                 | Briefcase     | Lucide  | slate-700   |
| Wheelchair              | Accessibility | Lucide  | slate-600   |
| Towing                  | Truck         | Lucide  | slate-600   |
| Est. Time               | Clock4        | Lucide  | slate-600   |
| Est. Distance           | CalendarRange | Lucide  | slate-600   |
| Est. Cost               | CreditCard    | Lucide  | slate-600   |
| Customer Name           | User          | Lucide  | slate-500   |
| Phone                   | Phone         | Lucide  | slate-500   |

---

## 📐 Grid Layouts

### **2-Column Grid** (Locations, Customer Details, Payment)

```css
display: grid
grid-template-columns: repeat(2, minmax(0, 1fr))
gap: 0.75rem
```

### **3-Column Grid** (Estimations)

```css
display: grid
grid-template-columns: repeat(3, minmax(0, 1fr))
gap: 0.75rem
```

### **4-Column Grid** (Vehicle Types)

```css
display: grid
grid-template-columns: repeat(4, minmax(0, 1fr))
gap: 0.5rem
```

---

**Visual Reference Created**: 2025-01-16  
**For Component**: `JobComposerEnhanced.tsx`  
**Status**: ✅ Production Ready
