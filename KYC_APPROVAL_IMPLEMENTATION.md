# KYC Approval – Implementation Guide

## Overview

### Current behavior

- Company schema has KYC fields with default `kycStatus = 'PENDING'`.  
  Source: `backend/prisma/schema.prisma:101`
- Super Admin UI shows KYC badges and form fields.  
  Sources: `frontend/super-admin/src/components/CompanyDetailsModal.js:68`, `frontend/super-admin/src/components/CompanyForm.js:411`
- Admin Companies backend sets `kycStatus: 'PENDING'` on company creation.  
  Source: `routes/companies.js:435`
- Admin Companies update endpoint does **not** apply `kycStatus` from the request, so status remains `PENDING`.
- A verify endpoint (`PATCH /api/admin/companies/:id/verify`) toggles `isVerified`, but it does not update `kycStatus`.  
  Source: `routes/companies.js:775`

### Target behavior

- Super Admin can approve KYC from the portal.
- On approval:
  - `kycStatus = 'APPROVED'`
  - `kycLastReviewedAt = now()`
  - `isVerified = true`
- On rejection:
  - `kycStatus = 'REJECTED'`
  - `kycLastReviewedAt = now()`
  - `isVerified = false`
- Optional expiry support via `kycExpiryAt`.

## Backend Changes

### Allow updating KYC fields via `PUT /api/admin/companies/:id`

- File: `routes/companies.js`
- Add to request body destructure (near other fields): `kycStatus`, `kycExpiryAt`.
- Validate and apply KYC fields to `updateData` (after other mappings, near where `updateData.isVerified` is handled – around `routes/companies.js:677`).

#### Suggested snippet

```js
const ALLOWED_KYC_STATUSES = [
  "PENDING",
  "SUBMITTED",
  "APPROVED",
  "REJECTED",
  "EXPIRED",
];

if (kycStatus !== undefined) {
  const normalized = String(kycStatus).toUpperCase();
  if (!ALLOWED_KYC_STATUSES.includes(normalized)) {
    return res.status(400).json({ error: "Invalid kycStatus" });
  }
  updateData.kycStatus = normalized;
  if (normalized === "APPROVED" || normalized === "REJECTED") {
    updateData.kycLastReviewedAt = new Date();
  }
  // Keep isVerified aligned to KYC
  updateData.isVerified = normalized === "APPROVED";
}

if (kycExpiryAt !== undefined) {
  updateData.kycExpiryAt = kycExpiryAt ? new Date(kycExpiryAt) : null;
}
```

### Optionally make verify endpoint enforce KYC status

- File: `routes/companies.js:775` (`PATCH /api/admin/companies/:id/verify`)
- Update logic to also set `kycStatus` and `kycLastReviewedAt`:

```js
const existing = await prisma.company.findUnique({ where: { id } });
const data = { isVerified: verified };
if (verified) {
  data.kycStatus = "APPROVED";
  data.kycLastReviewedAt = new Date();
} else {
  data.kycStatus = "PENDING";
}
const company = await prisma.company.update({
  where: { id },
  data,
  include: {
    owner: {
      select: { id: true, firstName: true, lastName: true, email: true },
    },
  },
});
```

- Keeps both approval paths consistent (one-click verify or granular update).

## Frontend (Super Admin) Changes

### Add API helper to verify companies (toggle KYC approval)

- File: `frontend/super-admin/src/services/api/companies.js`
- Add:

```js
verifyCompany: async (id, verified = true) => {
  const response = await api.patch(`/admin/companies/${id}/verify`, { verified });
  return response.data;
},
```

### Ensure `updateCompany` can send `kycStatus`

- `CompanyForm` already includes a KYC Status field (`frontend/super-admin/src/components/CompanyForm.js:411`).
- After backend change, submitting the form with `kycStatus` will persist it.

### Add Verify/Unverify actions in Companies page

- File: `frontend/super-admin/src/pages/Companies.js`
- In the actions column (alongside Edit/Delete), add buttons:
  - “Approve KYC” → `companiesAPI.verifyCompany(company.id, true)`
  - “Revoke KYC” → `companiesAPI.verifyCompany(company.id, false)`
- After action, refetch list or optimistically update the row. Display a toast.

### Keep KYC badges consistent

- KYC badge already shows `company.kycStatus`. After changes, it will reflect `APPROVED` / `REJECTED` as set.

## Test Plan

1. Seed an owner + company (`kycStatus = 'PENDING'`).
2. Via Super Admin:
   - Open Companies page and view a company; KYC shows `PENDING`.
   - Edit company and set `KYC Status = APPROVED`; save.
3. Expect:
   - Company row badge: `KYC APPROVED`
   - Company’s `isVerified = true`
   - Company’s `kycLastReviewedAt` set
4. Use the new “Approve KYC” button:
   - Expect `KYC -> APPROVED`, `isVerified = true`
5. Revoke with “Revoke KYC”:
   - `KYC` back to `PENDING`, `isVerified = false`

## cURL Smoke Tests

### Approve via verify endpoint

```bash
curl -X PATCH http://localhost:3000/api/admin/companies/{companyId}/verify \
  -H "Authorization: Bearer {SUPER_ADMIN_TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{"verified": true}'
```

### Approve via update endpoint (explicit KYC)

```bash
curl -X PUT http://localhost:3000/api/admin/companies/{companyId} \
  -H "Authorization: Bearer {SUPER_ADMIN_TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{"kycStatus":"APPROVED"}'
```

## Notes and Gotchas

- Do not silently accept invalid `kycStatus` values; return `400` to avoid dirty data.
- Align `isVerified` to `kycStatus` (`APPROVED` → `true`; others → `false`).
- Consider adding optional fields later:
  - `kycReviewerId` (admin who approved)
  - `kycNotes` (free text)
  - `kycDocuments` relation and checklist
- Company activation (`isActive`) is separate. Do **not** auto-activate on KYC approval unless desired.

## Where it was stuck (Root Cause)

- Backend update route ignored `kycStatus`, so the FE field never persisted changes.
- Frontend lacked a helper to call `/verify`; even when verifying, the server didn’t adjust `kycStatus`.

## Acceptance Criteria

- Super Admin can set KYC to `APPROVED` from the form or via a Verify button.
- `kycStatus`, `isVerified`, and `kycLastReviewedAt` update consistently.
- Companies listing and details reflect updated KYC state.
- No invalid KYC values are accepted.
