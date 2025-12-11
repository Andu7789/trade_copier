# MT5 Trade Copier

A professional, web-based MetaTrader 5 trade copying system that allows you to automatically replicate trades from a master account to multiple slave accounts with customizable risk parameters.

![MT5 Trade Copier](https://img.shields.io/badge/version-1.0.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.10+-blue.svg)
![React](https://img.shields.io/badge/react-18.2+-61dafb.svg)
![FastAPI](https://img.shields.io/badge/fastapi-0.104+-009688.svg)

## Features

### Core Functionality
- ✅ **Real-time Trade Copying** - Instantly replicate trades from master to slave accounts
- ✅ **Multiple Slave Accounts** - Connect unlimited slave accounts
- ✅ **Risk Management** - Individual lot multipliers and max/min lot sizes per account
- ✅ **Full Trade Operations** - Copy open, close, and modify (SL/TP) operations
- ✅ **Account Controls** - Start, stop, and pause individual accounts
- ✅ **Live Monitoring** - Real-time dashboard with account balances and trade status

### User Interface
- 🎨 **Professional Web UI** - Modern, responsive design using React and Tailwind CSS
- 📊 **Dashboard** - Overview of all accounts and active trades
- 📈 **Trade History** - Complete trade log with filtering
- 📝 **Activity Log** - Detailed system events and error tracking
- ⚙️ **Easy Configuration** - Simple account setup and risk parameter adjustment

### Security & Reliability
- 🔒 **Encrypted Credentials** - Passwords stored with encryption
- 🔄 **Auto-reconnection** - Automatic reconnection on network failures
- 📊 **Comprehensive Logging** - Track all operations for debugging
- ⚡ **Async Architecture** - Non-blocking, high-performance design

## Architecture

```
┌─────────────────────────────────────────┐
│     React Frontend (Port 3000)          │
│  - Modern UI with Tailwind CSS          │
│  - Real-time updates                    │
│  - Account management                   │
└─────────────────┬───────────────────────┘
                  │ REST API
┌─────────────────▼───────────────────────┐
│    FastAPI Backend (Port 8000)          │
│  - Trade Monitoring Service             │
│  - Trade Replication Engine             │
│  - MT5 Connection Manager               │
└─────────────────┬───────────────────────┘
                  │ MetaTrader5 API
┌─────────────────▼───────────────────────┐
│         MT5 Accounts                     │
│  Master Account → Slave Accounts        │
└─────────────────────────────────────────┘
```

## Technology Stack

**Backend:**
- Python 3.10+
- FastAPI (REST API)
- SQLAlchemy (ORM)
- SQLite (Database)
- MetaTrader5 Python Library
- AsyncIO (Concurrent operations)

**Frontend:**
- React 18
- Vite (Build tool)
- Tailwind CSS (Styling)
- Axios (API client)
- React Hot Toast (Notifications)
- Lucide React (Icons)

## Installation

### Prerequisites

1. **Python 3.10 or higher**
   ```bash
   python --version
   ```

2. **Node.js 18+ and npm**
   ```bash
   node --version
   npm --version
   ```

3. **MetaTrader 5 Terminal** installed on your system
   - Download from your broker or [metaquotes.net](https://www.metaquotes.net/en/metatrader5)

### Setup Instructions

#### 1. Clone the Repository

```bash
git clone <repository-url>
cd trade_copier
```

#### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Edit .env and set your SECRET_KEY
```

#### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install
```

## Running the Application

### Start Backend Server

```bash
cd backend
python main.py
```

The backend will start on `http://localhost:8000`

### Start Frontend Development Server

Open a new terminal:

```bash
cd frontend
npm run dev
```

The frontend will start on `http://localhost:3000`

### Access the Application

Open your browser and navigate to:
```
http://localhost:3000
```

## Usage Guide

### 1. Add Master Account

1. Click **"Add Account"** button
2. Fill in your MT5 account details:
   - Account Number
   - Server name
   - Login
   - Password
3. Check **"Set as Master Account"**
4. Click **"Add Account"**

### 2. Add Slave Accounts

1. Click **"Add Account"** for each slave account
2. Fill in MT5 account details
3. Configure risk parameters:
   - **Lot Multiplier**: Multiply master's lot size (e.g., 0.5 = 50%)
   - **Max Lot Size**: Maximum lot size limit
   - **Min Lot Size**: Minimum lot size limit
4. Click **"Add Account"**

### 3. Start Trading

1. Click **"Start"** on the master account to connect
2. Click **"Start"** on each slave account you want to activate
3. The system will now automatically copy all trades from master to active slaves

### 4. Monitor Trades

- View real-time account balances on the dashboard
- See all open trades in the **Trades** section
- Check the **Activity Log** for detailed events
- Filter trades by status (Open/Closed)

### 5. Control Accounts

- **Pause**: Temporarily stop copying new trades (keeps existing positions)
- **Stop**: Disconnect account completely
- **Settings**: Adjust lot multiplier and lot size limits
- **Delete**: Remove account from system

## Risk Management

### Lot Multiplier

The lot multiplier determines how much volume to trade on slave accounts relative to the master:

- **1.0** = Same lot size as master
- **0.5** = 50% of master's lot size
- **2.0** = Double master's lot size

**Example:**
- Master opens 1.0 lot on EURUSD
- Slave 1 (multiplier 0.5) opens 0.5 lot
- Slave 2 (multiplier 2.0) opens 2.0 lots

### Lot Size Limits

Set maximum and minimum lot sizes to protect accounts:

- **Max Lot Size**: Prevents opening trades larger than this
- **Min Lot Size**: Minimum trade size (usually 0.01)

**Example:**
- Master opens 10.0 lots
- Slave has multiplier 1.0 but max lot size 2.0
- Slave opens 2.0 lots (capped at maximum)

## Configuration

### Backend Configuration (.env)

```env
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite+aiosqlite:///./trade_copier.db
CORS_ORIGINS=http://localhost:3000,http://localhost:5173

# MT5 Settings
MT5_TIMEOUT=60000
TRADE_CHECK_INTERVAL=1.0
RECONNECT_DELAY=5
MAX_RECONNECT_ATTEMPTS=3
```

### Adjustable Parameters

Edit `backend/utils/config.py` to adjust:
- Trade check interval (default: 1 second)
- Reconnection settings
- Timeout values

## Troubleshooting

### Backend Issues

**"MT5 initialization failed"**
- Ensure MetaTrader 5 terminal is installed
- Check if MT5 terminal is running
- Verify account credentials are correct

**"Login failed"**
- Double-check account number, password, and server name
- Ensure account has API access enabled (check with broker)
- Verify server name matches exactly (case-sensitive)

**Database errors**
- Delete `trade_copier.db` and restart to recreate database
- Check write permissions in backend directory

### Frontend Issues

**Cannot connect to backend**
- Ensure backend is running on port 8000
- Check CORS settings in backend/.env
- Verify API_BASE_URL in frontend/src/services/api.js

**Build errors**
- Delete `node_modules` and run `npm install` again
- Clear npm cache: `npm cache clean --force`

### Trade Copying Issues

**Trades not copying**
- Verify master account status is "ACTIVE"
- Check slave accounts are "ACTIVE" (not paused/stopped)
- Review Activity Log for error messages
- Ensure symbols are available on slave accounts

**Incorrect lot sizes**
- Check lot multiplier settings
- Verify max/min lot size limits
- Some brokers have minimum lot sizes (usually 0.01)

## API Documentation

Once the backend is running, access the interactive API documentation:

```
http://localhost:8000/docs
```

### Key Endpoints

- `GET /api/accounts/` - List all accounts
- `POST /api/accounts/` - Add new account
- `POST /api/accounts/{id}/connect` - Connect account
- `GET /api/trades/` - List all trades
- `GET /api/status/logs` - Get activity logs
- `GET /api/status/system` - Get system status

## Security Considerations

1. **Password Encryption**: All passwords are encrypted before storage
2. **API Access**: Backend only accepts requests from configured CORS origins
3. **Local Storage**: Database and logs stored locally
4. **No Cloud**: All data remains on your machine

### Best Practices

- Use strong passwords for MT5 accounts
- Run on a secure, private network
- Regularly backup the database
- Monitor activity logs for suspicious activity
- Keep the application updated

## Project Structure

```
trade_copier/
├── backend/
│   ├── api/               # API endpoints
│   ├── core/              # Core business logic
│   ├── database/          # Database models & operations
│   ├── utils/             # Utilities (config, logging, encryption)
│   ├── main.py            # Application entry point
│   └── requirements.txt   # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── components/    # React components
│   │   ├── services/      # API client
│   │   └── App.jsx        # Main app component
│   ├── package.json       # Node dependencies
│   └── vite.config.js     # Vite configuration
└── README.md
```

## Development

### Running Tests

```bash
cd backend
pytest
```

### Building for Production

**Frontend:**
```bash
cd frontend
npm run build
```

The optimized build will be in `frontend/dist/`

**Backend:**
The backend runs with uvicorn in production mode:
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

This project is licensed under the MIT License.

## Disclaimer

**IMPORTANT:** This software is for educational purposes. Trading carries risk. Always test thoroughly with demo accounts before using with real money. The developers are not responsible for any financial losses incurred.

## Support

For issues and questions:
- Create an issue on GitHub
- Check existing issues for solutions
- Review the troubleshooting section

## Roadmap

Future enhancements planned:
- [ ] Trade filtering (by symbol, time, etc.)
- [ ] Email/SMS notifications
- [ ] Advanced risk management (max drawdown, daily limits)
- [ ] Performance analytics and reporting
- [ ] Multi-broker support improvements
- [ ] Cloud sync for settings
- [ ] Mobile app

---

**Made with ❤️ for MT5 traders**
