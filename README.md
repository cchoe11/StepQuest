# StepUp (StepQuest) — MVP

Dual-client step challenge with HealthKit ingestion and Flask backend.

## Quickstart

### Backend
```bash
cd backend
./run.sh
```

### Native (iOS)
```bash
cd native
npm install
npx pod-install
# Open ios project in Xcode, enable HealthKit, add NSHealthShareUsageDescription
npm run ios
```

### Web Pages
- http://localhost:5000/profile.html
- http://localhost:5000/journey.html
- http://localhost:5000/leaderboard.html

### Notes
- Set `native/src/LoginScreen.js` API host to your backend.
- JWT is returned on `/api/login`; stored in a global for MVP.
