# 💰 FinTool - AI-Powered Expense Tracking App

<div align="center">

![FinTool](https://img.shields.io/badge/FinTool-Expense%20Tracker-6366f1?style=for-the-badge)
![React Native](https://img.shields.io/badge/React_Native-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![MongoDB](https://img.shields.io/badge/MongoDB-47A248?style=for-the-badge&logo=mongodb&logoColor=white)
![AI Powered](https://img.shields.io/badge/AI-Powered-FF6B6B?style=for-the-badge&logo=openai&logoColor=white)

**A modern, AI-powered mobile expense tracking application with intelligent automation**

[Features](#-features) • [Tech Stack](#-tech-stack) • [Setup](#-local-setup) • [Deployment](#-deployment) • [API Docs](#-api-documentation)

</div>

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [Prerequisites](#-prerequisites)
- [Local Setup](#-local-setup)
- [Environment Variables](#-environment-variables)
- [Running the App](#-running-the-app)
- [API Documentation](#-api-documentation)
- [Project Structure](#-project-structure)
- [Deployment](#-deployment)
- [Testing](#-testing)
- [License](#-license)

---

## 🎯 Overview

**FinTool** is a comprehensive mobile expense tracking application that combines manual expense logging with AI-powered automation. It helps users manage their finances by automatically categorizing expenses, parsing bank statements, and reading SMS notifications from banks.

### Key Highlights

- 🤖 **AI-Powered Categorization** - Automatically categorizes expenses using OpenAI GPT-5.2
- 📄 **Smart Document Parsing** - Upload bank statements (PDF, CSV, Images) and extract all transactions
- 📱 **SMS Auto-Detection** - Reads bank SMS and automatically creates expense entries
- 📊 **Visual Analytics** - Beautiful charts showing spending patterns
- 🎨 **Modern UI** - Clean, intuitive mobile interface built with React Native
- 🔐 **Secure Authentication** - JWT-based secure login system

---

## ✨ Features

### Core Features

#### 1. **User Authentication**
- Secure registration and login
- JWT token-based authentication
- Password hashing with bcrypt
- Session management with AsyncStorage

#### 2. **Manual Expense Tracking**
- Add expenses with amount, description, and date
- Choose from 10 predefined categories
- Create custom categories
- View all expenses in chronological order
- Delete unwanted expenses
- Pull-to-refresh functionality

#### 3. **AI-Powered Category Prediction** 🤖
- Automatically suggests expense category based on description
- Uses OpenAI GPT-5.2 for intelligent predictions
- Learns common patterns (e.g., "groceries" → Groceries, "uber" → Transportation)
- One-tap category selection

#### 4. **Bank Statement Parsing** 📄
Upload statements in multiple formats:
- **PDF files** - Extracts text using PyPDF2
- **CSV files** - Parses transaction data with pandas
- **Images** - Uses OCR (pytesseract) to read scanned statements
- AI automatically categorizes each extracted transaction

#### 5. **SMS Auto-Detection** 📱
- Reads bank SMS notifications
- Parses payment details (amount, merchant, date)
- AI-powered categorization of transactions
- Requires SMS permission (handled gracefully)

#### 6. **Analytics Dashboard** 📊
- **Total Expenses** - Overall spending summary
- **Monthly Trends** - Bar chart showing expenses over last 6 months
- **Category Breakdown** - Pie chart showing spending by category
- Interactive visualizations
- Real-time data updates

#### 7. **Category Management**
- **10 Predefined Categories:**
  - Food & Dining
  - Transportation
  - Shopping
  - Bills & Utilities
  - Entertainment
  - Healthcare
  - Education
  - Groceries
  - Travel
  - Other
- Create unlimited custom categories
- Each category has a distinct icon

---

## 🛠️ Tech Stack

### Frontend (Mobile App)
- **Framework:** React Native with Expo
- **Navigation:** Expo Router (file-based routing)
- **State Management:** React Context API + AsyncStorage
- **HTTP Client:** Axios
- **Charts:** react-native-gifted-charts
- **Icons:** Expo Vector Icons (Ionicons)
- **File Upload:** expo-document-picker, expo-image-picker
- **SMS:** expo-sms
- **Date Handling:** date-fns

### Backend (API Server)
- **Framework:** FastAPI (Python)
- **Database:** MongoDB with Motor (async driver)
- **Authentication:** JWT with python-jose, passlib (bcrypt)
- **AI Integration:** Emergent Integrations (OpenAI GPT-5.2)
- **File Processing:**
  - PyPDF2 (PDF parsing)
  - pytesseract (OCR)
  - pandas (CSV parsing)
  - Pillow (Image processing)
  - pdf2image (PDF to image conversion)

### Database
- **MongoDB** - NoSQL document database
- **Collections:**
  - users
  - expenses
  - categories

---

## 📦 Prerequisites

Before you begin, ensure you have the following installed on your desktop:

### Required Software

1. **Node.js** (v18 or higher)
   ```bash
   # Check version
   node --version
   ```
   Download from: https://nodejs.org/

2. **Python** (v3.11 or higher)
   ```bash
   # Check version
   python --version
   ```
   Download from: https://www.python.org/

3. **MongoDB** (v5.0 or higher)
   ```bash
   # Check version
   mongod --version
   ```
   Download from: https://www.mongodb.com/try/download/community

4. **Yarn** (Package Manager)
   ```bash
   # Install globally
   npm install -g yarn
   ```

5. **Expo CLI** (for mobile development)
   ```bash
   # Install globally
   npm install -g expo-cli
   ```

6. **Tesseract OCR** (for image text extraction)
   - **macOS:** `brew install tesseract`
   - **Ubuntu/Debian:** `sudo apt-get install tesseract-ocr`
   - **Windows:** Download from https://github.com/UB-Mannheim/tesseract/wiki

### Optional Software

- **Expo Go App** - Install on your mobile device from App Store/Play Store for testing
- **Android Studio** or **Xcode** - For running on emulators/simulators

---

## 🚀 Local Setup

### Step 1: Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/fintool.git
cd fintool
```

### Step 2: Set Up MongoDB

```bash
# Start MongoDB service
# macOS/Linux:
sudo systemctl start mongod

# Or if using MongoDB Compass, just ensure MongoDB is running on default port 27017
```

Verify MongoDB is running:
```bash
mongosh
# Should connect to MongoDB shell
```

### Step 3: Set Up Backend

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# macOS/Linux:
source venv/bin/activate
# Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cat > .env << EOL
MONGO_URL=mongodb://localhost:27017
DB_NAME=fintool
EMERGENT_LLM_KEY=your_openai_api_key_here
SECRET_KEY=your_secret_key_for_jwt_here
EOL

# Edit .env and add your OpenAI API key
# You can get one from: https://platform.openai.com/api-keys
```

### Step 4: Set Up Frontend

```bash
# Navigate to frontend directory (from project root)
cd frontend

# Install dependencies
yarn install

# Create .env file
cat > .env << EOL
EXPO_PUBLIC_BACKEND_URL=http://localhost:8001
EOL
```

---

## 🔧 Environment Variables

### Backend (.env)

Create `backend/.env` with the following variables:

```env
# MongoDB Configuration
MONGO_URL=mongodb://localhost:27017
DB_NAME=fintool

# AI Configuration (OpenAI API Key)
EMERGENT_LLM_KEY=sk-your-openai-api-key-here

# JWT Secret Key (generate a random string)
SECRET_KEY=your-super-secret-jwt-key-change-in-production
```

**How to get OpenAI API Key:**
1. Go to https://platform.openai.com/
2. Sign up or log in
3. Navigate to API Keys section
4. Create a new API key
5. Copy and paste it as `EMERGENT_LLM_KEY`

### Frontend (.env)

Create `frontend/.env` with:

```env
# Backend API URL
EXPO_PUBLIC_BACKEND_URL=http://localhost:8001

# Optional: For development
EXPO_USE_FAST_RESOLVER=1
```

---

## 🏃 Running the App

### Start Backend Server

```bash
# From backend directory
cd backend

# Activate virtual environment
source venv/bin/activate  # macOS/Linux
# or
venv\Scripts\activate     # Windows

# Run server
uvicorn server:app --reload --host 0.0.0.0 --port 8001
```

Backend will be available at: **http://localhost:8001**

API docs at: **http://localhost:8001/docs**

### Start Frontend (Expo)

```bash
# From frontend directory (new terminal)
cd frontend

# Start Expo development server
yarn start
# or
npx expo start
```

**Testing Options:**

1. **Expo Go App (Easiest)**
   - Install Expo Go on your mobile device
   - Scan the QR code displayed in terminal
   - App will load on your phone

2. **iOS Simulator** (macOS only)
   - Press `i` in the Expo terminal
   - Requires Xcode installed

3. **Android Emulator**
   - Press `a` in the Expo terminal
   - Requires Android Studio installed

4. **Web Browser** (Limited functionality)
   - Press `w` in the Expo terminal
   - Opens in browser (SMS and some native features won't work)

---

## 📚 API Documentation

### Base URL
```
http://localhost:8001/api
```

### Authentication Endpoints

#### Register
```http
POST /api/auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "password123",
  "name": "John Doe"
}

Response: 200 OK
{
  "access_token": "eyJhbGc...",
  "token_type": "bearer"
}
```

#### Login
```http
POST /api/auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "password123"
}

Response: 200 OK
{
  "access_token": "eyJhbGc...",
  "token_type": "bearer"
}
```

### Expense Endpoints

All expense endpoints require authentication header:
```
Authorization: Bearer YOUR_TOKEN_HERE
```

#### Create Expense
```http
POST /api/expenses
Authorization: Bearer TOKEN
Content-Type: application/json

{
  "amount": 250.50,
  "category": "Food & Dining",
  "description": "Lunch at restaurant",
  "date": "2025-01-15",
  "payment_method": "Credit Card"
}
```

#### Get All Expenses
```http
GET /api/expenses
Authorization: Bearer TOKEN
```

#### Delete Expense
```http
DELETE /api/expenses/{expense_id}
Authorization: Bearer TOKEN
```

### AI Endpoints

#### Predict Category
```http
POST /api/ai/categorize
Authorization: Bearer TOKEN
Content-Type: multipart/form-data

description: "Bought groceries from walmart"

Response: { "category": "Groceries" }
```

#### Parse SMS
```http
POST /api/sms/parse
Authorization: Bearer TOKEN
Content-Type: application/json

{
  "sms_text": "Dear customer, Rs 500 debited from your account at SWIGGY on 2025-01-15"
}

Response: {
  "amount": 500.0,
  "description": "SWIGGY",
  "date": "2025-01-15",
  "category": "Food & Dining"
}
```

#### Upload Bank Statement
```http
POST /api/statement/upload
Authorization: Bearer TOKEN
Content-Type: multipart/form-data

file: <PDF/CSV/Image file>
```

### Analytics Endpoint

```http
GET /api/analytics
Authorization: Bearer TOKEN

Response: {
  "total_expenses": 1800.50,
  "monthly_expenses": { "2025-01": 1800.50 },
  "category_breakdown": {
    "Food & Dining": 250.50,
    "Transportation": 50.0
  }
}
```

For interactive API documentation, visit: **http://localhost:8001/docs**

---

## 📁 Project Structure

```
fintool/
├── backend/
│   ├── server.py              # Main FastAPI application
│   ├── requirements.txt       # Python dependencies
│   ├── .env                   # Environment variables (create this)
│   └── venv/                  # Virtual environment (created on setup)
│
├── frontend/
│   ├── app/                   # Expo Router app directory
│   │   ├── (tabs)/           # Tab navigation screens
│   │   │   ├── home.tsx      # Expense list screen
│   │   │   ├── add.tsx       # Add expense screen
│   │   │   ├── analytics.tsx # Analytics dashboard
│   │   │   └── profile.tsx   # Profile & settings
│   │   ├── auth/             # Authentication screens
│   │   │   ├── login.tsx
│   │   │   └── register.tsx
│   │   ├── _layout.tsx       # Root layout
│   │   └── index.tsx         # Entry point
│   ├── contexts/
│   │   └── AuthContext.tsx   # Authentication context
│   ├── assets/               # Images and fonts
│   ├── package.json
│   ├── app.json              # Expo configuration
│   └── .env                  # Environment variables (create this)
│
├── README.md                  # This file
└── PROJECT_SUMMARY.md         # Technical documentation
```

---

## 🚢 Deployment

### Option 1: Deploy Backend to Railway

1. Create account at https://railway.app/
2. Create new project
3. Add MongoDB database
4. Add Python service from GitHub
5. Configure environment variables:
   - `MONGO_URL` - From Railway MongoDB
   - `DB_NAME=fintool`
   - `EMERGENT_LLM_KEY` - Your OpenAI key
   - `SECRET_KEY` - Your JWT secret
6. Deploy automatically from GitHub

### Option 2: Deploy Backend to Render

1. Create account at https://render.com/
2. Create Web Service
3. Connect GitHub repository
4. Select `backend` directory
5. Set build command: `pip install -r requirements.txt`
6. Set start command: `uvicorn server:app --host 0.0.0.0 --port $PORT`
7. Add environment variables

### Option 3: Deploy Frontend with Expo EAS

```bash
# Install EAS CLI
npm install -g eas-cli

# Login to Expo
eas login

# Configure EAS
cd frontend
eas build:configure

# Build for Android
eas build --platform android

# Build for iOS (requires Apple Developer account)
eas build --platform ios

# Submit to stores
eas submit
```

### Option 4: Docker Deployment

Create `docker-compose.yml`:
```yaml
version: '3.8'

services:
  mongodb:
    image: mongo:5.0
    ports:
      - "27017:27017"
    volumes:
      - mongo-data:/data/db

  backend:
    build: ./backend
    ports:
      - "8001:8001"
    environment:
      - MONGO_URL=mongodb://mongodb:27017
      - DB_NAME=fintool
      - EMERGENT_LLM_KEY=${EMERGENT_LLM_KEY}
      - SECRET_KEY=${SECRET_KEY}
    depends_on:
      - mongodb

volumes:
  mongo-data:
```

Deploy:
```bash
docker-compose up -d
```

---

## 🧪 Testing

### Backend Testing

```bash
# Test basic API
curl http://localhost:8001/api/

# Test registration
curl -X POST http://localhost:8001/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"test123","name":"Test User"}'
```

### Frontend Testing

```bash
# From frontend directory
cd frontend

# Run linter
yarn lint

# Type check
npx tsc --noEmit

# Test on device using Expo Go
yarn start
```

---

## 🐛 Known Issues & Limitations

1. **iOS SMS Reading** - iOS doesn't allow apps to read SMS, so auto-detection only works on Android
2. **OCR Accuracy** - Image-based statement parsing depends on image quality
3. **Rate Limits** - OpenAI API has rate limits; consider caching predictions

---

## 🔒 Security Considerations

1. **API Keys** - Never commit `.env` files to version control
2. **JWT Secret** - Use a strong, random secret key in production
3. **HTTPS** - Always use HTTPS in production for API calls
4. **Rate Limiting** - Add rate limiting to prevent abuse

---

## 📝 License

This project is licensed under the MIT License.

---

## 🙏 Acknowledgments

- **OpenAI** - For GPT API powering intelligent features
- **Expo** - For amazing React Native development experience
- **FastAPI** - For high-performance Python web framework
- **MongoDB** - For flexible document database

---

<div align="center">

**Built with ❤️ using React Native, FastAPI, and AI**

⭐ Star this repo if you find it helpful!

</div>
