# Owner Panel Drivers Page - Complete Fix Guide

## Critical Issues and Fixes

### 1. Form Field Names - Replace in Drivers.js

**Lines 408-450 (Add Driver Modal Form)**

Replace the "Full Name" field with separate First Name and Last Name:

```javascript
// REPLACE THIS:
<div>
    <label className="block text-sm font-medium text-gray-700 mb-1">Full Name</label>
    <input
        type="text"
        className="input"
        value={driverForm.name}
        onChange={(e) => setDriverForm({ ...driverForm, name: e.target.value })}
        required
    />
</div>

// WITH THIS:
<div>
    <label className="block text-sm font-medium text-gray-700 mb-1">First Name *</label>
    <input
        type="text"
        className="input"
        value={driverForm.firstName}
        onChange={(e) => setDriverForm({ ...driverForm, firstName: e.target.value })}
        required
    />
</div>
<div>
    <label className="block text-sm font-medium text-gray-700 mb-1">Last Name *</label>
    <input
        type="text"
        className="input"
        value={driverForm.lastName}
        onChange={(e) => setDriverForm({ ...driverForm, lastName: e.target.value })}
        required
    />
</div>
```

**Add Password Field (after email/phone fields)**

```javascript
<div>
  <label className="block text-sm font-medium text-gray-700 mb-1">
    Password *
  </label>
  <input
    type="password"
    className="input"
    placeholder="Min 8 characters"
    value={driverForm.password}
    onChange={(e) => setDriverForm({ ...driverForm, password: e.target.value })}
    required
    minLength="8"
  />
  <p className="text-xs text-gray-500 mt-1">Driver will use this to log in</p>
</div>
```

**Fix Status Field - Use uppercase values**

```javascript
<div>
  <label className="block text-sm font-medium text-gray-700 mb-1">Status</label>
  <select
    className="input"
    value={driverForm.status}
    onChange={(e) => setDriverForm({ ...driverForm, status: e.target.value })}
  >
    <option value="ACTIVE">Active</option>
    <option value="PENDING">Pending</option>
    <option value="INACTIVE">Inactive</option>
  </select>
</div>
```

### 2. Edit Driver Modal - Same Changes

Find the Edit Driver modal form (around line 530-580) and apply the same changes:

- Replace `name` with `firstName` and `lastName`
- Add password field (optional for edit, with note "Leave blank to keep current password")
- Update status dropdown to use uppercase values

### 3. Delete Button Text

Find the delete button in the driver actions and change text:

```javascript
// REPLACE:
<button
    onClick={() => handleDeleteDriver(driver.id)}
    className="text-red-600 hover:text-red-900"
    title="Delete driver"
>
    <TrashIcon className="w-5 h-5" />
</button>

// WITH:
<button
    onClick={() => handleDeleteDriver(driver.id)}
    className="text-orange-600 hover:text-orange-900"
    title="Deactivate driver"
>
    <TrashIcon className="w-5 h-5" />
</button>
```

And update the confirmation message in `handleDeleteDriver`:

```javascript
if (
  !window.confirm(
    "Are you sure you want to deactivate this driver? They will no longer be able to log in."
  )
)
  return;
```

### 4. Backend Response Handler

The backend returns lowercase status values, so ensure all status comparisons are case-insensitive (already fixed in the code we updated earlier).

---

## Testing Checklist

### Create Driver

- [ ] Fill out firstName, lastName, email, phone, password
- [ ] Select status (ACTIVE, PENDING, or INACTIVE)
- [ ] Add license info and expiry date
- [ ] Submit form
- [ ] Verify driver appears in list
- [ ] Check driver can log in with provided password

### Update Driver

- [ ] Click edit on existing driver
- [ ] Modify firstName, lastName
- [ ] Change status
- [ ] Update license expiry
- [ ] Submit changes
- [ ] Verify changes reflected in list

### Delete/Deactivate Driver

- [ ] Click delete/deactivate button
- [ ] Confirm action
- [ ] Verify driver status changes to TERMINATED
- [ ] Verify driver appears as inactive in list
- [ ] Verify driver cannot log in

### Status Changes

- [ ] Use status dropdown to change driver status
- [ ] Verify status updates immediately
- [ ] Check all status badges display correctly (Active=green, Pending=yellow, Suspended=red, etc.)

---

## Quick Fix Script

Since manual editing is tedious, here's what needs to happen:

1. **State initialization** - ✅ Already fixed
2. **resetForm function** - ✅ Already fixed
3. **openEditModal function** - ✅ Already fixed
4. **Status helpers** - ✅ Already fixed

5. **TODO: Form JSX** - Needs manual update:
   - Add Driver Modal form (line ~408)
   - Edit Driver Modal form (line ~530)
   - Delete button text and confirmation

The core logic is fixed, just need to update the JSX form fields to match the new state structure.

---

## Alternative Quick Fix

If editing JSX is difficult, update the `handleAddDriver` function to transform the data:

```javascript
const handleAddDriver = async (e) => {
  e.preventDefault();
  try {
    // Transform name into firstName/lastName if needed
    let submitData = { ...driverForm };

    if (driverForm.name && !driverForm.firstName) {
      const nameParts = driverForm.name.trim().split(" ");
      submitData.firstName = nameParts[0];
      submitData.lastName = nameParts.slice(1).join(" ") || nameParts[0];
      delete submitData.name;
    }

    // Ensure status is uppercase
    if (submitData.status) {
      submitData.status = submitData.status.toUpperCase();
    }

    await driversAPI.createDriver(submitData);
    toast.success("Driver added successfully");
    setShowAddModal(false);
    resetForm();
    loadDrivers();
  } catch (error) {
    toast.error(error.response?.data?.message || "Failed to add driver");
  }
};
```

This way the form can keep using `name` field but backend gets correct `firstName`/`lastName`.

---

**Recommendation**: Update the JSX forms to properly use firstName/lastName for better UX and data clarity.
