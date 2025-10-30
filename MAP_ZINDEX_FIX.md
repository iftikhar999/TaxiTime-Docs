# 🗺️ Map Z-Index Fix - Job Creation Panel Overlay Issue

## 🐛 Problem

The Leaflet map was appearing **above** the job creation panel when it slid in from the right, making it impossible to interact with the form.

**User Report:**

> "map is hovering above the create job form"

---

## 🔍 Root Cause

### Leaflet's Default Z-Index

Leaflet maps use high z-index values internally:

- **Map container**: `z-index: 400`
- **Map panes**: `z-index: 400-1000`
- **Markers/Popups**: `z-index: 600+`
- **Tooltips**: `z-index: 650+`

### Previous Panel Z-Index

The job creation panel was using:

- **Panel**: `z-50` (50)
- **Overlay**: `z-40` (40)

**Result:** Map (400-1000) > Panel (50) = Map appears on top ❌

---

## ✅ Solution

### Updated Z-Index Values

**File:** `/frontend/dispatch/src/components/layout/GridDispatchLayout.tsx`

```tsx
// BEFORE (❌ Map overlays the panel)
<div className="... z-50 ...">     {/* Panel: z-index 50 */}
<div className="... z-40 ...">     {/* Overlay: z-index 40 */}

// AFTER (✅ Panel overlays the map)
<div className="... z-[1100] ..."> {/* Panel: z-index 1100 */}
<div className="... z-[1050] ..."> {/* Overlay: z-index 1050 */}
```

---

## 📊 Z-Index Hierarchy

Now the stacking order is correct:

```
┌─────────────────────────────────────┐
│  Job Creation Panel (z-1100) ✅     │ ← Top layer
├─────────────────────────────────────┤
│  Overlay Backdrop (z-1050)          │
├─────────────────────────────────────┤
│  Leaflet Map (z-400-1000)           │
├─────────────────────────────────────┤
│  Header (z-10)                      │
├─────────────────────────────────────┤
│  Grid Layout (z-0 / relative)       │ ← Base layer
└─────────────────────────────────────┘
```

### Why These Values?

1. **z-[1050]** - Overlay

   - Higher than Leaflet's max (1000)
   - Blocks interaction with map
   - Dims background

2. **z-[1100]** - Panel
   - Higher than overlay (1050)
   - Top of stacking context
   - Fully interactive

---

## 🎯 Code Changes

### Change 1: Job Creation Panel

**Location:** Line 83-86

```diff
  <div
-   className={`fixed top-0 right-0 h-full w-[480px] bg-white shadow-2xl border-l border-slate-200 transform transition-transform duration-300 ease-in-out z-50 ${
+   className={`fixed top-0 right-0 h-full w-[480px] bg-white shadow-2xl border-l border-slate-200 transform transition-transform duration-300 ease-in-out z-[1100] ${
      showJobCreation ? "translate-x-0" : "translate-x-full"
    }`}
  >
```

### Change 2: Overlay Backdrop

**Location:** Line 112-115

```diff
  {showJobCreation && (
    <div
-     className="fixed inset-0 bg-black/20 z-40 transition-opacity duration-300"
+     className="fixed inset-0 bg-black/20 z-[1050] transition-opacity duration-300"
      onClick={onCloseJobCreation}
    />
  )}
```

---

## 🧪 Testing

### Test Scenarios:

1. **Open Job Creation Panel**

   - Click "+ Create Job" button
   - Panel slides in from right ✅
   - Map is behind panel ✅
   - Overlay dims map ✅

2. **Interact with Form**

   - Click on input fields ✅
   - Type customer name ✅
   - See autocomplete dropdown ✅
   - All form elements clickable ✅

3. **Autocomplete Dropdowns**

   - Customer search dropdown appears ✅
   - Pickup location dropdown appears ✅
   - Dropoff location dropdown appears ✅
   - Dropdowns are above panel content ✅

4. **Close Panel**
   - Click X button → Panel closes ✅
   - Click overlay → Panel closes ✅
   - Panel slides out smoothly ✅

---

## 🎨 Visual Hierarchy

### When Panel is Closed:

```
Map is fully visible and interactive
No overlay
Z-index: map (400-1000) is highest
```

### When Panel is Open:

```
┌──────────────────┬─────────────┐
│                  │   PANEL     │ ← z-1100
│                  │             │
│  MAP (dimmed)    │  Customer   │
│  ↑↑↑ Can't       │  Pickup     │
│  interact        │  Dropoff    │
│                  │  [Create]   │
│                  │             │
└──────────────────┴─────────────┘
     ↑ z-1050 overlay blocks map
```

---

## 📝 Best Practices for Z-Index

### Current Z-Index Scale:

| Component          | Z-Index  | Purpose               |
| ------------------ | -------- | --------------------- |
| Base Layout        | 0        | Default layer         |
| Header             | 10       | Above content         |
| Map Panes          | 400-1000 | Leaflet internals     |
| Overlay Backdrop   | 1050     | Dim background        |
| Job Creation Panel | 1100     | Top interactive layer |
| Modals (if added)  | 1200+    | Above everything      |

### Guidelines:

1. **Use Tailwind arbitrary values** for custom z-index:

   - `z-[1100]` instead of extending Tailwind config
   - Easier to see the exact value in code

2. **Leave gaps between values**:

   - Don't use 1100, 1101, 1102
   - Use 1100, 1150, 1200
   - Makes it easier to insert layers later

3. **Document high z-index values**:

   - Comment why specific values are needed
   - Reference this document

4. **Group related elements**:
   - Panel at 1100
   - Panel overlay at 1050
   - Both work together

---

## 🔧 Related Components

### JobComposerComplete Dropdowns

The autocomplete dropdowns inside the panel also use high z-index:

```tsx
// Customer search dropdown
<div className="absolute z-50 ...">  {/* z-50 is fine */}

// Location autocomplete dropdowns
<div className="absolute z-50 ...">  {/* z-50 is fine */}
```

These `z-50` values are **relative to the panel** (which is now at z-1100), so they actually appear at approximately z-1100 + 50 = z-1150 in the global stacking context. This is correct! ✅

---

## 🚀 Status

**Issue:** FIXED ✅

**Changes:**

- ✅ Panel z-index: 50 → 1100
- ✅ Overlay z-index: 40 → 1050
- ✅ Map stays below panel
- ✅ Form fully interactive
- ✅ Dropdowns work correctly

**Testing:**

- ✅ Panel slides in properly
- ✅ Map is behind panel
- ✅ All form elements clickable
- ✅ Panel closes correctly

---

## 💡 Future Considerations

### If adding new overlays:

1. **Toast Notifications**: Use `z-[1500]`
2. **Error Modals**: Use `z-[1400]`
3. **Confirmation Dialogs**: Use `z-[1300]`
4. **Job Details Modal**: Use `z-[1200]`

Keep the job creation panel at `z-[1100]` as the standard sliding panel layer.

---

✨ **Panel now properly overlays the map!** 🎉
