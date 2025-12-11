# MT5 Trade Copier - Detailed Setup Guide

This guide will walk you through setting up the MT5 Trade Copier from scratch.

## Table of Contents
1. [System Requirements](#system-requirements)
2. [Installing Prerequisites](#installing-prerequisites)
3. [Setting Up the Backend](#setting-up-the-backend)
4. [Setting Up the Frontend](#setting-up-the-frontend)
5. [First-Time Configuration](#first-time-configuration)
6. [Testing the Setup](#testing-the-setup)
7. [Common Issues](#common-issues)

## System Requirements

### Minimum Requirements
- **OS**: Windows 10/11, macOS 10.15+, or Linux (Ubuntu 20.04+)
- **RAM**: 4 GB minimum, 8 GB recommended
- **Storage**: 1 GB free space
- **Network**: Stable internet connection

### Software Requirements
- Python 3.10 or higher
- Node.js 18 or higher
- MetaTrader 5 terminal
- A modern web browser (Chrome, Firefox, Edge, Safari)

## Installing Prerequisites

### 1. Install Python

**Windows:**
1. Download Python from [python.org](https://www.python.org/downloads/)
2. Run installer and **check "Add Python to PATH"**
3. Verify installation:
   ```cmd
   python --version
   ```

**macOS:**
```bash
# Using Homebrew
brew install python@3.10
```

**Linux:**
```bash
sudo apt update
sudo apt install python3.10 python3-pip python3-venv
```

### 2. Install Node.js

**Windows/macOS:**
Download from [nodejs.org](https://nodejs.org/) and run the installer

**Linux:**
```bash
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt-get install -y nodejs
```

Verify installation:
```bash
node --version
npm --version
```

### 3. Install MetaTrader 5

1. Download MT5 from your broker or [metaquotes.net](https://www.metaquotes.net/en/metatrader5)
2. Install and open MT5 terminal
3. Log in to at least one account to verify it works

**Important**: MT5 must be installed for the Python MetaTrader5 library to work.

## Setting Up the Backend

### Step 1: Navigate to Backend Directory

```bash
cd trade_copier/backend
```

### Step 2: Create Virtual Environment

**Windows:**
```cmd
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

You should see `(venv)` in your terminal prompt.

### Step 3: Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

This will install:
- FastAPI
- Uvicorn
- SQLAlchemy
- MetaTrader5
- And other dependencies

### Step 4: Create Environment File

```bash
# Copy example env file
cp .env.example .env
```

Edit `.env` file:
```env
SECRET_KEY=your-random-secret-key-change-this
DATABASE_URL=sqlite+aiosqlite:///./trade_copier.db
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

**Generate a secure SECRET_KEY:**

```python
# Run this in Python
import secrets
print(secrets.token_urlsafe(32))
```

Copy the output and use it as your SECRET_KEY.

### Step 5: Test Backend

```bash
python main.py
```

You should see:
```
🚀 Starting MT5 Trade Copier...
✅ Trade Copier Service Started
INFO:     Started server process
INFO:     Uvicorn running on http://0.0.0.0:8000
```

Test by opening: `http://localhost:8000` in your browser.

You should see:
```json
{
  "message": "MT5 Trade Copier API",
  "version": "1.0.0",
  "status": "running"
}
```

Press `Ctrl+C` to stop the server.

## Setting Up the Frontend

### Step 1: Navigate to Frontend Directory

Open a **new terminal** window:

```bash
cd trade_copier/frontend
```

### Step 2: Install Dependencies

```bash
npm install
```

This will install all React dependencies.

### Step 3: Test Frontend

```bash
npm run dev
```

You should see:
```
  VITE v5.0.8  ready in 500 ms

  ➜  Local:   http://localhost:3000/
  ➜  Network: use --host to expose
```

Open `http://localhost:3000` in your browser.

You should see the MT5 Trade Copier interface.

## First-Time Configuration

### Step 1: Start Both Servers

**Terminal 1 (Backend):**
```bash
cd backend
source venv/bin/activate  # or venv\Scripts\activate on Windows
python main.py
```

**Terminal 2 (Frontend):**
```bash
cd frontend
npm run dev
```

### Step 2: Add Your Master Account

1. Open `http://localhost:3000` in browser
2. Click **"Add Account"** button
3. Fill in details:
   ```
   Account Number: 12345678
   Server: YourBroker-Server
   Login: 12345678
   Password: your_password
   ☑ Set as Master Account
   ```
4. Click **"Add Account"**

### Step 3: Connect Master Account

1. Find your new account in the list
2. Click the chevron to expand details
3. Click **"Start"** button
4. Status should change to **"ACTIVE"**
5. Balance and equity should update

### Step 4: Add Slave Accounts

1. Click **"Add Account"** again
2. Fill in slave account details
3. Configure risk settings:
   ```
   Lot Multiplier: 0.5  (trades at 50% of master)
   Max Lot Size: 10.0
   Min Lot Size: 0.01
   ```
4. Click **"Add Account"**
5. Click **"Start"** to activate

### Step 5: Verify Trade Copying

1. Open a trade manually on your **Master Account** in MT5
2. Watch the **Activity Log** in the web interface
3. You should see:
   - "New trade detected" for master
   - "Trade opened" for each slave account
4. Check the **Trades** section to see all copied trades

## Testing the Setup

### Test 1: Account Connection

1. Add a demo account
2. Click "Start"
3. Check Activity Log for:
   - ✅ "Account connected: [number]"
   - ❌ No error messages

### Test 2: Trade Copying

1. Open a small trade on master (0.01 lots)
2. Verify trade appears in Trades list
3. Check slave account in MT5 to confirm trade copied
4. Modify SL/TP on master trade
5. Verify SL/TP updated on slave
6. Close master trade
7. Verify slave trade closes

### Test 3: Risk Management

1. Set slave lot multiplier to 0.5
2. Open 1.0 lot trade on master
3. Verify slave opens 0.5 lot trade
4. Set max lot size to 0.1 on slave
5. Open 1.0 lot trade on master
6. Verify slave opens only 0.1 lot (capped)

### Test 4: Account Controls

1. Test **Pause**:
   - Pause slave account
   - Open trade on master
   - Verify trade NOT copied to paused slave
2. Test **Resume**:
   - Resume slave account
   - Open new trade on master
   - Verify trade copied again
3. Test **Stop**:
   - Stop slave account
   - Verify status changes to "STOPPED"

## Common Issues

### Issue 1: "MT5 initialization failed"

**Solution:**
1. Verify MT5 terminal is installed
2. Open MT5 and log in manually to test
3. Close all MT5 instances and try again
4. On Windows, run terminal as Administrator

### Issue 2: "Login failed" for account

**Solution:**
1. Double-check credentials:
   - Account number
   - Login (may be different from account number)
   - Password
   - Server name (exact match, case-sensitive)
2. Test login in MT5 terminal manually
3. Contact broker to enable API access
4. Some brokers require special "investor" password

### Issue 3: Backend won't start

**Solution:**
```bash
# Check Python version
python --version  # Should be 3.10+

# Recreate virtual environment
rm -rf venv
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Check for port conflicts
# Something else using port 8000?
lsof -i :8000  # On Mac/Linux
netstat -ano | findstr :8000  # On Windows
```

### Issue 4: Frontend shows "Cannot connect to backend"

**Solution:**
1. Verify backend is running on port 8000
2. Check backend terminal for errors
3. Test backend directly: `http://localhost:8000`
4. Check CORS settings in backend/.env
5. Try hard refresh in browser (Ctrl+Shift+R)

### Issue 5: Database errors

**Solution:**
```bash
cd backend
# Backup and reset database
mv trade_copier.db trade_copier.db.backup
# Restart backend - it will create new database
python main.py
```

### Issue 6: Trades not copying

**Check these:**
1. Master account status = "ACTIVE" ✅
2. Slave account status = "ACTIVE" ✅
3. Activity Log shows "Trade monitor started" ✅
4. No errors in Activity Log
5. Symbol exists on slave account
6. Slave account has sufficient margin

**Debug steps:**
```bash
# Check backend logs
cd backend
tail -f logs/trade_copier_*.log
```

### Issue 7: Incorrect lot sizes on slave

**Verify:**
1. Lot multiplier setting
2. Max lot size limit
3. Min lot size (some brokers require 0.01 minimum)
4. Broker's lot size step (some only allow 0.1, 0.5, 1.0)

## Advanced Configuration

### Running on Different Ports

**Backend:**
Edit `backend/main.py`:
```python
uvicorn.run("main:app", host="0.0.0.0", port=8080, reload=True)
```

**Frontend:**
Edit `frontend/vite.config.js`:
```javascript
server: {
  port: 3001,
  proxy: {
    '/api': 'http://localhost:8080'  // Match backend port
  }
}
```

### Running as System Service

**Linux (systemd):**

Create `/etc/systemd/system/mt5-copier-backend.service`:
```ini
[Unit]
Description=MT5 Trade Copier Backend
After=network.target

[Service]
Type=simple
User=youruser
WorkingDirectory=/path/to/trade_copier/backend
Environment="PATH=/path/to/trade_copier/backend/venv/bin"
ExecStart=/path/to/trade_copier/backend/venv/bin/python main.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable mt5-copier-backend
sudo systemctl start mt5-copier-backend
```

### Production Deployment

For production:

**Backend:**
```bash
pip install gunicorn
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

**Frontend:**
```bash
npm run build
# Serve the dist/ folder with nginx or apache
```

## Next Steps

1. ✅ Test with demo accounts first
2. ✅ Verify all trades copy correctly
3. ✅ Test pause/resume functionality
4. ✅ Monitor for several days
5. ✅ Gradually increase lot sizes
6. ✅ Consider using real accounts

## Getting Help

- Check logs in `backend/logs/`
- Review Activity Log in web interface
- Check terminal output for errors
- Create GitHub issue with:
  - Error messages
  - Steps to reproduce
  - Backend logs
  - System information

---

**Ready to trade?** Make sure to test thoroughly with demo accounts before going live!
