# 🚀 Production Deployment Guide - Zone-Based Tariff System

**Project:** A_B_TAXI Complete System  
**Date:** October 16, 2025  
**Status:** Ready for Production

---

## 📋 TABLE OF CONTENTS

1. [Pre-Deployment Checklist](#pre-deployment-checklist)
2. [Database Migration](#database-migration)
3. [Backend Deployment](#backend-deployment)
4. [Frontend Deployments](#frontend-deployments)
5. [Environment Configuration](#environment-configuration)
6. [Post-Deployment Verification](#post-deployment-verification)
7. [Rollback Procedures](#rollback-procedures)

---

## ✅ PRE-DEPLOYMENT CHECKLIST

### Code Quality

- [x] All Phase 1-5 features implemented (3,500+ lines)
- [x] Database schema finalized (Zone, ZoneTariff, VehicleZone tables)
- [x] Backend APIs tested (18 endpoints)
- [x] Owner Panel UI complete (4 major components)
- [x] Dispatch Panel integration complete (zone detection)
- [x] Testing infrastructure ready

### Database

- [ ] Backup current production database
- [ ] Review migration files in `/backend/prisma/migrations/`
- [ ] Test migrations on staging database
- [ ] Document rollback migration scripts

### Dependencies

- [ ] Run `npm audit` on all projects
- [ ] Update critical security patches
- [ ] Lock dependency versions in package.json
- [ ] Test with locked versions

### Configuration

- [ ] Environment variables documented
- [ ] API keys secured (Google Maps, etc.)
- [ ] Database connection strings ready
- [ ] CORS origins configured
- [ ] Rate limiting settings reviewed

### Documentation

- [ ] API documentation updated
- [ ] Architecture diagrams current
- [ ] Testing guide provided
- [ ] Deployment guide (this document) reviewed

---

## 🗄️ DATABASE MIGRATION

### Step 1: Backup Production Database

```bash
# PostgreSQL backup
pg_dump -U your_user -d taxi_production -F c -f backup_$(date +%Y%m%d_%H%M%S).dump

# Verify backup
pg_restore --list backup_*.dump | head -20
```

### Step 2: Review Migration Files

**Location:** `/Applications/A_B_TAXI/backend/prisma/migrations/`

**Key Migrations:**

1. `*_add_zone_tables` - Zone, ZoneTariff, VehicleZone tables
2. `*_add_zone_geometry` - PostGIS geometry columns
3. `*_add_zone_indices` - Performance indices for zone queries

**Schema Changes:**

```sql
-- Zone table
CREATE TABLE "Zone" (
  id UUID PRIMARY KEY,
  companyId UUID REFERENCES "Company",
  name TEXT NOT NULL,
  description TEXT,
  type TEXT CHECK(type IN ('circle', 'polygon', 'rectangle')),
  geometry JSONB NOT NULL,
  color TEXT,
  isActive BOOLEAN DEFAULT true,
  createdAt TIMESTAMP DEFAULT NOW(),
  updatedAt TIMESTAMP DEFAULT NOW()
);

-- ZoneTariff table (many-to-many)
CREATE TABLE "ZoneTariff" (
  id UUID PRIMARY KEY,
  zoneId UUID REFERENCES "Zone" ON DELETE CASCADE,
  tariffId UUID REFERENCES "Tariff" ON DELETE CASCADE,
  isDefault BOOLEAN DEFAULT false,
  createdAt TIMESTAMP DEFAULT NOW(),
  UNIQUE(zoneId, tariffId)
);

-- VehicleZone table (many-to-many with permissions)
CREATE TABLE "VehicleZone" (
  id UUID PRIMARY KEY,
  vehicleId UUID REFERENCES "Vehicle" ON DELETE CASCADE,
  zoneId UUID REFERENCES "Zone" ON DELETE CASCADE,
  isApproved BOOLEAN DEFAULT false,
  canOperate BOOLEAN DEFAULT true,
  assignedAt TIMESTAMP DEFAULT NOW(),
  UNIQUE(vehicleId, zoneId)
);

-- Spatial index for zone detection
CREATE INDEX idx_zone_geometry ON "Zone" USING GIN (geometry);
```

### Step 3: Apply Migrations

```bash
cd /Applications/A_B_TAXI/backend

# Dry run (check what will happen)
npx prisma migrate status

# Apply migrations
npx prisma migrate deploy

# Verify schema
npx prisma db pull
npx prisma generate
```

### Step 4: Seed Initial Data (Optional)

```bash
# Create test zones for major cities
node scripts/seed-zones.js

# Or manually via Prisma Studio
npx prisma studio
```

---

## 🖥️ BACKEND DEPLOYMENT

### Step 1: Build Backend

```bash
cd /Applications/A_B_TAXI/backend

# Install production dependencies only
npm ci --production

# Run tests
npm test

# Build if using TypeScript
npm run build
```

### Step 2: Environment Variables

**Create `.env.production`:**

```bash
# Database
DATABASE_URL="postgresql://user:password@production-host:5432/taxi_production?schema=public"

# Server
NODE_ENV=production
PORT=3000

# Authentication
JWT_SECRET="your-super-secret-jwt-key-change-in-production"
JWT_EXPIRES_IN="24h"

# CORS
ALLOWED_ORIGINS="https://owner.yourdomain.com,https://dispatch.yourdomain.com,https://www.yourdomain.com"

# Google Maps
GOOGLE_MAPS_API_KEY="your-production-google-maps-api-key"

# AWS (if using)
AWS_REGION="us-east-1"
AWS_ACCESS_KEY_ID="your-aws-key"
AWS_SECRET_ACCESS_KEY="your-aws-secret"

# Rate Limiting
RATE_LIMIT_WINDOW_MS=900000  # 15 minutes
RATE_LIMIT_MAX_REQUESTS=100

# Logging
LOG_LEVEL=info
LOG_FILE_PATH=/var/log/taxi/backend.log
```

### Step 3: Deploy Backend

**Option A: PM2 (Process Manager)**

```bash
# Install PM2 globally
npm install -g pm2

# Start with PM2
pm2 start server.js --name taxi-backend --env production

# Enable startup script
pm2 startup
pm2 save

# Monitor
pm2 logs taxi-backend
pm2 monit
```

**Option B: Docker**

```dockerfile
# Dockerfile
FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci --production
COPY . .
EXPOSE 3000
CMD ["node", "server.js"]
```

```bash
# Build and run
docker build -t taxi-backend:latest .
docker run -d -p 3000:3000 --env-file .env.production taxi-backend:latest
```

**Option C: Cloud Platforms**

```bash
# Heroku
heroku create taxi-backend-prod
git push heroku main

# AWS Elastic Beanstalk
eb init
eb create taxi-backend-prod

# DigitalOcean App Platform
doctl apps create --spec app-spec.yaml
```

### Step 4: Setup Reverse Proxy (Nginx)

```nginx
# /etc/nginx/sites-available/taxi-backend

server {
    listen 80;
    server_name api.yourdomain.com;

    location / {
        proxy_pass http://localhost:3000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
    }
}
```

```bash
# Enable site and restart nginx
sudo ln -s /etc/nginx/sites-available/taxi-backend /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### Step 5: SSL Certificate (Let's Encrypt)

```bash
# Install certbot
sudo apt install certbot python3-certbot-nginx

# Obtain certificate
sudo certbot --nginx -d api.yourdomain.com

# Auto-renewal test
sudo certbot renew --dry-run
```

---

## 🎨 FRONTEND DEPLOYMENTS

### Owner Panel

**Step 1: Build**

```bash
cd /Applications/A_B_TAXI/frontend/owner-panel

# Install dependencies
npm ci

# Set production API URL
echo "REACT_APP_API_URL=https://api.yourdomain.com" > .env.production

# Build
npm run build

# Output: build/ directory
```

**Step 2: Deploy**

**Option A: Static Hosting (Netlify/Vercel)**

```bash
# Netlify CLI
npm install -g netlify-cli
netlify deploy --prod --dir=build

# Vercel CLI
npm install -g vercel
vercel --prod
```

**Option B: AWS S3 + CloudFront**

```bash
# Upload to S3
aws s3 sync build/ s3://taxi-owner-panel-prod --delete

# Invalidate CloudFront cache
aws cloudfront create-invalidation --distribution-id YOUR_DIST_ID --paths "/*"
```

**Option C: Nginx Static Files**

```bash
# Copy build files
sudo cp -r build/* /var/www/taxi-owner-panel/

# Nginx config
server {
    listen 80;
    server_name owner.yourdomain.com;
    root /var/www/taxi-owner-panel;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }
}
```

### Dispatch Panel

**Step 1: Build**

```bash
cd /Applications/A_B_TAXI/frontend/dispatch

# Install dependencies
npm ci

# Set production API URL
echo "VITE_API_URL=https://api.yourdomain.com" > .env.production

# Build
npm run build

# Output: dist/ directory
```

**Step 2: Deploy** (Same options as Owner Panel)

### Public Website

**Step 1: Build**

```bash
cd /Applications/A_B_TAXI/frontend/website

# Install dependencies
npm ci

# Set production API URL
echo "NEXT_PUBLIC_API_URL=https://api.yourdomain.com" > .env.production

# Build Next.js
npm run build

# Output: .next/ directory
```

**Step 2: Deploy**

**Option A: Vercel (Recommended for Next.js)**

```bash
vercel --prod
```

**Option B: PM2**

```bash
pm2 start npm --name taxi-website -- start
```

### Mobile Apps (React Native)

**Step 1: Configure**

```bash
# Update API URL in config
# /mobile/passenger-app/src/config/api.js
# /mobile/driver-app/src/config/api.js

export const API_URL = 'https://api.yourdomain.com';
```

**Step 2: Build**

```bash
# iOS
cd ios
pod install
cd ..
npx react-native run-ios --configuration Release

# Android
npx react-native run-android --variant=release
```

**Step 3: Submit to Stores**

```bash
# iOS (TestFlight/App Store)
# Follow Apple's distribution guide
xcodebuild -archivePath ...

# Android (Play Console)
cd android
./gradlew bundleRelease
# Upload .aab to Play Console
```

---

## ⚙️ ENVIRONMENT CONFIGURATION

### Required Environment Variables

| Variable              | Backend | Owner Panel | Dispatch | Description           |
| --------------------- | ------- | ----------- | -------- | --------------------- |
| `DATABASE_URL`        | ✅      | ❌          | ❌       | PostgreSQL connection |
| `JWT_SECRET`          | ✅      | ❌          | ❌       | Authentication secret |
| `GOOGLE_MAPS_API_KEY` | ✅      | ✅          | ✅       | Maps integration      |
| `API_URL`             | ❌      | ✅          | ✅       | Backend endpoint      |
| `NODE_ENV`            | ✅      | ✅          | ✅       | Environment mode      |
| `PORT`                | ✅      | ❌          | ❌       | Server port           |
| `ALLOWED_ORIGINS`     | ✅      | ❌          | ❌       | CORS whitelist        |

### Security Considerations

**API Keys:**

- Store in environment variables, never in code
- Use different keys for dev/staging/production
- Restrict API keys by domain/IP
- Rotate keys regularly

**Database:**

- Use strong passwords (min 32 chars)
- Enable SSL connections
- Restrict network access
- Regular backups with encryption

**Authentication:**

- Use strong JWT secrets (min 64 chars)
- Set appropriate token expiration
- Implement refresh tokens
- Enable rate limiting

**CORS:**

- Only whitelist known domains
- Don't use `*` wildcard in production
- Validate Origin headers

---

## 🧪 POST-DEPLOYMENT VERIFICATION

### Health Checks

**Backend:**

```bash
# Test API health
curl https://api.yourdomain.com/health
# Expected: {"status":"ok","timestamp":"..."}

# Test zone endpoints
curl https://api.yourdomain.com/api/zones \
  -H "Authorization: Bearer YOUR_TOKEN"

# Test zone detection
curl -X POST https://api.yourdomain.com/api/zones/detect \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{"lat":40.7580,"lng":-73.9855,"companyId":"uuid"}'
```

**Frontend:**

```bash
# Check if sites are live
curl -I https://owner.yourdomain.com
curl -I https://dispatch.yourdomain.com
curl -I https://www.yourdomain.com

# Check if API connections work (browser console)
# Navigate to each site and check Network tab
```

### Smoke Tests

**Owner Panel:**

1. Login with owner credentials
2. Navigate to Zones page
3. Create a test zone (circle)
4. Navigate to Tariffs page
5. Link tariff to zone
6. Navigate to Fleet page
7. Assign zone to vehicle

**Dispatch Panel:**

1. Login with dispatcher credentials
2. Create new job
3. Select pickup location inside zone
4. Verify zone detected
5. Verify correct tariff selected
6. Complete job creation

**Database:**

```sql
-- Verify zone records
SELECT COUNT(*) FROM "Zone";

-- Verify zone-tariff links
SELECT COUNT(*) FROM "ZoneTariff";

-- Verify vehicle-zone assignments
SELECT COUNT(*) FROM "VehicleZone";

-- Test zone detection query
SELECT * FROM "Zone"
WHERE ST_Contains(
  ST_GeomFromGeoJSON(geometry::TEXT),
  ST_MakePoint(-73.9855, 40.7580)
);
```

### Monitoring Setup

**Application Monitoring:**

```bash
# Install PM2 monitoring module
pm2 install pm2-logrotate

# Setup alerts
pm2 set pm2:autodump true
pm2 save
```

**Database Monitoring:**

```sql
-- Create monitoring views
CREATE VIEW zone_stats AS
SELECT
  COUNT(*) as total_zones,
  COUNT(*) FILTER (WHERE "isActive" = true) as active_zones,
  COUNT(DISTINCT "companyId") as companies_with_zones
FROM "Zone";

-- Monitor performance
SELECT
  schemaname,
  tablename,
  indexname,
  idx_scan,
  idx_tup_read,
  idx_tup_fetch
FROM pg_stat_user_indexes
WHERE tablename IN ('Zone', 'ZoneTariff', 'VehicleZone');
```

**Error Tracking:**

```bash
# Setup Sentry (optional)
npm install @sentry/node

# In backend/server.js
const Sentry = require('@sentry/node');
Sentry.init({ dsn: 'your-sentry-dsn' });
```

### Performance Testing

**Load Test Zones API:**

```bash
# Install k6
brew install k6  # macOS
# or sudo apt install k6  # Ubuntu

# Create test script
cat > load-test.js << 'EOF'
import http from 'k6/http';
import { check } from 'k6';

export let options = {
  stages: [
    { duration: '30s', target: 20 },
    { duration: '1m', target: 20 },
    { duration: '30s', target: 0 },
  ],
};

export default function() {
  let res = http.post('https://api.yourdomain.com/api/zones/detect', {
    lat: 40.7580,
    lng: -73.9855,
    companyId: 'uuid'
  }, {
    headers: { 'Authorization': 'Bearer TOKEN' }
  });

  check(res, {
    'status is 200': (r) => r.status === 200,
    'response time < 500ms': (r) => r.timings.duration < 500,
  });
}
EOF

# Run load test
k6 run load-test.js
```

---

## 🔄 ROLLBACK PROCEDURES

### If Deployment Fails

**Database Rollback:**

```bash
# Restore from backup
pg_restore -U user -d taxi_production backup_YYYYMMDD_HHMMSS.dump

# Or migrate down (if Prisma supports)
npx prisma migrate resolve --rolled-back MIGRATION_NAME
```

**Backend Rollback:**

```bash
# PM2
pm2 stop taxi-backend
pm2 delete taxi-backend
git checkout previous-stable-tag
npm ci --production
pm2 start server.js --name taxi-backend

# Docker
docker stop taxi-backend
docker rm taxi-backend
docker run -d -p 3000:3000 taxi-backend:previous-tag
```

**Frontend Rollback:**

```bash
# Netlify
netlify rollback

# AWS S3
aws s3 sync s3://taxi-owner-panel-backup/ s3://taxi-owner-panel-prod/

# Vercel
vercel rollback
```

### Emergency Procedures

**Critical Bug Found:**

1. Immediately revert to previous stable version
2. Notify all users via email/SMS
3. Post incident report
4. Fix bug in development
5. Re-test thoroughly
6. Re-deploy with proper versioning

**Database Corruption:**

1. Stop all services writing to database
2. Restore from most recent backup
3. Verify data integrity
4. Resume services
5. Investigate root cause

**Security Breach:**

1. Immediately revoke all API keys
2. Rotate JWT secrets (forces re-login)
3. Change database passwords
4. Audit access logs
5. Patch vulnerability
6. Generate new keys and deploy

---

## 📊 DEPLOYMENT TIMELINE

### Estimated Timeline

| Task                 | Duration      | Dependency         |
| -------------------- | ------------- | ------------------ |
| Database backup      | 10-30 min     | -                  |
| Database migration   | 5-15 min      | Backup complete    |
| Backend deployment   | 15-30 min     | Migration complete |
| Owner Panel build    | 5-10 min      | Backend deployed   |
| Dispatch Panel build | 5-10 min      | Backend deployed   |
| Website build        | 5-10 min      | Backend deployed   |
| SSL setup            | 10-20 min     | DNS configured     |
| Smoke testing        | 30-60 min     | All deployed       |
| **TOTAL**            | **2-3 hours** | -                  |

### Deployment Windows

**Recommended:**

- Off-peak hours (2 AM - 6 AM local time)
- Weekdays (Tuesday-Thursday)
- After thorough staging tests

**Avoid:**

- Peak business hours
- Fridays/weekends (limited support)
- Holidays or special events

---

## ✅ FINAL CHECKLIST

Before going live:

- [ ] All code committed and tagged
- [ ] Database backed up successfully
- [ ] Migrations tested on staging
- [ ] Environment variables configured
- [ ] API keys secured
- [ ] SSL certificates installed
- [ ] Health checks passing
- [ ] Smoke tests completed
- [ ] Monitoring/alerts setup
- [ ] Team notified of deployment
- [ ] Rollback procedure documented
- [ ] Support team briefed

After going live:

- [ ] Monitor error logs for 24 hours
- [ ] Check performance metrics
- [ ] Verify user feedback
- [ ] Document any issues
- [ ] Schedule post-deployment review

---

## 🎉 SUCCESS CRITERIA

**Deployment is SUCCESSFUL when:**

1. ✅ All services running without errors
2. ✅ Database migrations applied correctly
3. ✅ Health endpoints responding
4. ✅ Owner Panel accessible and functional
5. ✅ Dispatch Panel detecting zones correctly
6. ✅ Website loading properly
7. ✅ Mobile apps connecting to API
8. ✅ No critical errors in logs
9. ✅ Performance within acceptable limits
10. ✅ Users can complete full workflows

---

## 📞 SUPPORT & CONTACTS

**Technical Lead:** [Your Name]  
**DevOps:** [DevOps Team]  
**Database Admin:** [DBA Contact]  
**On-Call:** [On-Call Schedule]

**Emergency Hotline:** [Phone Number]  
**Slack Channel:** #taxi-deployments  
**Documentation:** https://docs.yourdomain.com

---

## 📚 RELATED DOCUMENTATION

- [Architecture Visual Overview](/docs/ARCHITECTURE_VISUAL_OVERVIEW.md)
- [Complete Status Report](/docs/COMPLETE_STATUS_REPORT.md)
- [Owner Panel Testing Guide](/docs/OWNER_PANEL_TESTING_GUIDE.md)
- [API Documentation](/backend/API_DOCUMENTATION.md)
- [Database Schema](/backend/prisma/schema.prisma)

---

**Deployment Guide Version:** 1.0  
**Last Updated:** October 16, 2025  
**Status:** 🚀 **READY FOR PRODUCTION**

---

**Good luck with your deployment! 🎉**
