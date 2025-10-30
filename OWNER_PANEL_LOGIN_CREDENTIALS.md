# Owner Panel Login Credentials

## Working Test Account

### Primary Test Owner

```
Email: owner@testcompany.com
Password: password123
Company: Test CRUD Company
Brand: Updated CRUD Corp
Company Code: CRUD001
```

**Status**: ✅ Active and verified with proper company linkage

## How to Test

1. Start the backend server:

   ```bash
   cd /Applications/A_B_TAXI/backend
   npm start
   ```

2. Start the owner panel:

   ```bash
   cd /Applications/A_B_TAXI/frontend/owner-panel
   npm start
   ```

3. Navigate to http://localhost:3004

4. Click the test account box on the login screen or manually enter:

   - Email: `owner@testcompany.com`
   - Password: `password123`

5. You should be logged in and redirected to the dashboard

## Database State

This test owner account was created using the `create-test-owner.js` script and is properly linked to:

- A valid company record in the database
- Has OWNER role permissions
- Is active and verified
- Can access all owner panel features

## Other Owners in Database

There are 18+ other owner accounts in the database, but most lack proper company linkage (companyId is NULL). The test account above is the primary working credential for testing owner panel functionality.

## Re-creating Test Owner

If you need to recreate the test owner account:

```bash
cd /Applications/A_B_TAXI/backend
node create-test-owner.js
```

This will:

- Create a company if none exists
- Create the test owner account linked to that company
- Set up proper permissions and verification

---

**Last Updated**: Current session
**Verified**: Yes - Account tested and confirmed working
