# Quick Start Guide

Get up and running in 5 minutes!

## Prerequisites Check

```bash
# Verify Python (need 3.10+)
python --version

# Verify Node.js (need 18+)
node --version

# Verify MetaTrader 5 is installed
```

## Step 1: Install Backend (2 minutes)

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create environment file
cp .env.example .env

# Start backend
python main.py
```

✅ Backend running at http://localhost:8000

## Step 2: Install Frontend (2 minutes)

**Open a NEW terminal:**

```bash
cd frontend

# Install dependencies
npm install

# Start frontend
npm run dev
```

✅ Frontend running at http://localhost:3000

## Step 3: Add Your First Account (1 minute)

1. Open http://localhost:3000 in browser
2. Click **"Add Account"**
3. Enter your MT5 details:
   - Account Number
   - Server
   - Login
   - Password
   - ☑ Check "Set as Master Account"
4. Click **"Add Account"**
5. Click **"Start"** to connect

## Step 4: Add Slave Accounts

1. Click **"Add Account"** again
2. Enter slave account details
3. Set lot multiplier (e.g., 0.5 for 50%)
4. Click **"Add Account"**
5. Click **"Start"** to activate

## Step 5: Test It!

1. Open a small trade on your master account in MT5
2. Watch it automatically copy to slave accounts
3. Check the **Trades** section
4. View **Activity Log** for details

## That's It!

You're now automatically copying trades!

### Important Settings

- **Lot Multiplier**: Controls trade size on slaves (0.5 = 50% of master)
- **Max Lot Size**: Prevents trades larger than this limit
- **Pause**: Temporarily stops copying (keeps existing trades)
- **Stop**: Fully disconnects account

### Need Help?

- Check `SETUP_GUIDE.md` for detailed instructions
- Check `README.md` for full documentation
- Review Activity Log in the app for errors

### ⚠️ Important

**Always test with demo accounts first!** Verify everything works before using real money.

---

**Happy Trading!** 🚀
