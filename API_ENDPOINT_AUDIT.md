# API Endpoint Audit — 2026-04-21

Cross-reference of every HTTP endpoint called by each client against what the backend actually mounts.

## Summary

| Client | Called | Exist | Missing |
|---|---|---|---|
| Passenger (`mobile/passenger-app-v2`) | 83 | 43 | **40** |
| Driver (`mobile/driver-app-v1`) | 3 | 3 | **1** |
| Dispatch portal (`frontend/dispatch`) | 10 | 5 | **5** |

> Driver app is lean because most of its traffic goes over Socket.IO, not HTTP. Don't let the small count fool you — the socket surface is wide.

## ❌ Missing endpoints (by client, alphabetised)

### Passenger app — 40 missing
| Method | Path | First call site |
|---|---|---|
| DELETE | `/api/users/avatar` | `services/userService.js:149` |
| GET | `/api/dispatch/zones/calculate-fare` | `services/companyService.js:95` |
| GET | `/api/drivers/:id` | `services/driverService.js:86` |
| GET | `/api/drivers/:id/location` | `services/driverService.js:109` |
| GET | `/api/drivers/:id/reviews` | `services/driverService.js:139` |
| GET | `/api/drivers/:id/stats` | `services/driverService.js:240` |
| GET | `/api/drivers/available` | `services/driverService.js:28` |
| GET | `/api/drivers/nearby` | `services/driverService.js:63` |
| GET | `/api/messages/conversations` | `services/notificationService.js:110` |
| GET | `/api/notifications/history` | `services/notificationService.js:166` |
| GET | `/api/notifications/preferences` | `services/notificationService.js:118` |
| GET | `/api/notifications/unread-count` | `services/notificationService.js:241` |
| GET | `/api/payments/history` | `screens/payments/PaymentMethodsScreen.tsx:50` |
| GET | `/api/payments/wallet/balance` | `services/walletService.js:15` |
| GET | `/api/payments/wallet/transactions` | `services/walletService.js:47` |
| GET | `/api/promo-codes/available` | `screens/payments/PromoCodesScreen.tsx:39` |
| GET | `/api/ratings/my` | `services/walletService.js:134` |
| GET | `/api/ratings/user/:userId` | `services/driverService.js:139` |
| POST | `/api/auth/refresh` | `services/apiClient.js:99` |
| POST | `/api/drivers/:id/eta` | `services/driverService.js:176` |
| POST | `/api/drivers/:id/report` | `services/driverService.js:272` |
| POST | `/api/drivers/check-availability` | `services/driverService.js:207` |
| POST | `/api/notifications/test` | `services/notificationService.js:293` |
| POST | `/api/payments/process` | `services/walletService.js:230` |
| POST | `/api/payments/promo` | `services/walletService.js:293` |
| POST | `/api/payments/record` | `screens/completion/RateDriverScreen.tsx:73` |
| POST | `/api/payments/refund` | `services/walletService.js:343` |
| POST | `/api/payments/wallet/add` | `services/walletService.js:78` |
| POST | `/api/payments/wallet/withdraw` | `services/walletService.js:107` |
| POST | `/api/public/dispatch/jobs` | `services/companyService.js:210` |
| POST | `/api/public/jobs/:id/status` | referenced in api.js |
| PUT | `/api/messages/:id/read` | `services/notificationService.js:198` |
| PUT | `/api/notifications/:id/read` | `services/notificationService.js:198` |
| PUT | `/api/notifications/preferences` | `services/notificationService.js:141` |
| PUT | `/api/payments/methods/:id` | `services/walletService.js:204` |
| PUT | `/api/payments/methods/:id/default` | `services/walletService.js:204` |
| PUT | `/api/users/avatar` | `services/userService.js:106` |
| PUT | `/api/users/password` | `services/userService.js:321` |
| PUT | `/api/users/phone` | `services/userService.js:348` |
| PUT | `/api/users/saved-locations` | `services/userService.js:226` |

### Driver app — 1 missing
| Method | Path | First call site |
|---|---|---|
| GET | `/api/messages/conversation/:userId` | `screens/Chat/PassengerChatScreen.tsx:69` |

Plus (from the earlier audit, not recaptured here):
- `POST /api/emergency/alert` — SOS button, critical
- `POST /api/mobile/driver/jobs/payment` — job completion, critical
- `POST /api/mobile/driver/location/batch` — offline queue flush
- `POST /api/mobile/driver/payments` — offline queue flush
- `GET /api/drivers/documents` — document screen

### Dispatch portal — 5 missing
| Method | Path | First call site |
|---|---|---|
| GET | `/api/customers/:customerId` | `services/customerService.ts:125` |
| GET | `/api/dispatch/map-settings` | `services/zoneService.ts:295` |
| GET | `/api/dispatch/tariffs` | `services/zoneService.ts:175` |
| GET | `/api/dispatch/zones/:zoneId/tariffs` | `services/zoneService.ts:223` |
| POST | `/api/customers/:customerId/save-card` | `services/customerService.ts:125` |

## Priority order for building

🔴 **Tier 1 — currently breaking observed flows**
1. `POST /api/mobile/driver/jobs/payment` — driver can't complete jobs
2. `POST /api/auth/refresh` — passenger sessions die permanently on token expiry
3. `POST /api/emergency/alert` — SOS button dead (code on prod server missing)

🟡 **Tier 2 — user-facing empty data**
4. `GET /api/payments/wallet/balance`
5. `GET /api/payments/wallet/transactions`
6. `GET /api/payments/history`
7. `GET /api/notifications/unread-count` (drives the bell badge)
8. `GET /api/notifications/preferences` + `PUT /api/notifications/preferences`

🟢 **Tier 3 — nice-to-have / feature-gated**
9. Driver location + nearby (passenger app "find driver" screen)
10. Ratings / reviews read endpoints
11. Wallet top-up/withdraw
12. Dispatch tariff/map settings

Sources: subagent audit 2026-04-21; verified cross-reference against `backend/server.js` mount points and `backend/routes/*.js`.
