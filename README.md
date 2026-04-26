# SafeWalk AI 🚶‍♀️🛡️

> AI-powered night walk safety application for women

An intelligent safety companion that uses advanced AI, real-time location tracking, and emergency response systems to keep women safe during night walks.

## 🌟 Features

### Core Safety Features
- **Real-time Risk Scoring**: AI-powered risk assessment using audio, visual, location, and contextual data
- **Emergency SOS**: One-tap emergency alert system that notifies family and emergency services
- **Live Location Tracking**: WebSocket-based GPS tracking with family dashboard
- **Audio Analysis**: Detects distress keywords and sound patterns using Azure AI Speech
- **Safe Route Recommendations**: AI-suggested routes based on crime data and street safety metrics

### Technology Highlights
- **AI-Powered Analysis**: GPT-4o for context analysis, Computer Vision for environmental assessment
- **Multi-language Support**: Keyword detection in multiple languages (Indonesian, English, etc.)
- **On-device Fallback**: Picovoice Porcupine for offline keyword detection
- **Real-time Communication**: WebSocket connections for instant location updates
- **Cloud-Native Architecture**: Azure services for scalability and reliability

## 🏗️ Project Structure

```
safewalk-ai/
├── backend/                    # Python FastAPI backend
│   ├── app/
│   │   ├── api/               # REST & WebSocket endpoints
│   │   ├── services/          # Azure AI service integrations
│   │   ├── core/              # Risk engine & data pipeline
│   │   ├── models/            # Pydantic models
│   │   └── db/                # Database clients
│   ├── tests/                 # Unit and integration tests
│   ├── main.py               # FastAPI application
│   └── requirements.txt
│
├── mobile/                     # React Native/Expo app
│   ├── src/
│   │   ├── screens/           # Navigation screens
│   │   ├── components/        # Reusable components
│   │   ├── services/          # API & WebSocket clients
│   │   └── hooks/             # Custom React hooks
│   ├── package.json
│   └── tsconfig.json
│
└── notebooks/                  # Jupyter analysis notebooks
    ├── 01_crime_data_eda.py
    ├── 02_audio_preprocessing.py
    └── 03_risk_scoring_prototype.py
```

## 🚀 Quick Start

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup environment
cp .env.example .env
# Edit .env with your Azure credentials

# Run development server
python main.py
# Server runs at http://localhost:8000
```

### Mobile Setup

```bash
cd mobile

# Install dependencies
npm install

# Start Expo development server
npm start

# Run on iOS simulator
npm run ios

# Run on Android emulator
npm run android
```

### Notebooks

```bash
cd notebooks

# Start Jupyter
jupyter notebook

# Open notebooks for analysis
# - 01_crime_data_eda.py: Crime statistics analysis
# - 02_audio_preprocessing.py: Audio signal processing
# - 03_risk_scoring_prototype.py: Risk algorithm testing
```

## 🔑 Key Components

### 1. Risk Scoring Engine
**File**: `backend/app/core/risk_engine.py`

Calculates overall risk score (0.0-1.0) using weighted combination:
- **Audio Score (35%)**: Keyword detection, voice pattern analysis
- **Visual Score (25%)**: Environmental assessment via computer vision
- **Context Score (20%)**: Time, day, user activity patterns
- **Location Score (20%)**: Crime statistics, street safety rating

```python
# Usage
from app.core.risk_engine import RiskScoringEngine, RiskInput

engine = RiskScoringEngine()
result = engine.calculate_risk(RiskInput(
    audio_score=0.8,
    visual_score=0.6,
    context_score=0.5,
    location_score=0.7
))
# Result: RiskResult(final_score=0.67, risk_level=WARNING, should_trigger_emergency=False)
```

### 2. Data Processing Pipeline
**File**: `backend/app/core/pipeline.py`

5-stage pipeline for sensor data processing:
1. **Ingestion**: Receive raw audio + GPS
2. **Validation**: Verify data integrity
3. **Preprocessing**: Audio filtering, GPS smoothing
4. **Structuring**: Normalize and sync data
5. **AI Dispatch**: Send to Azure AI services

### 3. Emergency Response System
**File**: `backend/app/api/emergency.py`

Simultaneous parallel actions on emergency trigger:
- Send SMS alerts to family (Azure Communication Services)
- Auto-call 112 emergency services
- Push notifications via Notification Hubs
- Save emergency record to Cosmos DB

```python
# Endpoint
POST /api/emergency/trigger
{
    "user_id": "user123",
    "latitude": 1.3521,
    "longitude": 103.8198,
    "emergency_type": "sos"
}
```

### 4. Real-time Location Tracking
**File**: `backend/app/api/location.py`

WebSocket endpoint for live GPS streaming:
```
ws://localhost:8000/ws/location/{user_id}
```

Receives location updates every ~1 second, stores in Cosmos DB, forwards to family members.

### 5. Azure AI Integration

#### Speech Service (`backend/app/services/speech_service.py`)
- Detects emergency keywords: "tolong", "help", "bahaya", "minta tolong"
- Returns detection confidence score
- Analyzes audio characteristics (distress indicators)

#### OpenAI Service (`backend/app/services/openai_service.py`)
- Contextual analysis of situations using GPT-4o
- Generates safety recommendations
- Calculates context-based risk score

#### Maps Service (`backend/app/services/maps_service.py`)
- Location safety scoring based on crime data
- Safe route recommendations
- Nearby amenity detection

## 📱 Mobile Features

### Screens
- **HomeScreen**: Dashboard with quick actions
- **JourneyScreen**: Active journey tracking with map
- **EmergencyScreen**: Quick emergency trigger interface

### Components
- **MapView**: Interactive map with route visualization
- **SOSButton**: Large emergency trigger button
- **StatusBar**: Real-time risk and metrics display

### Hooks
- **useLocation**: GPS tracking with high accuracy
- **useWebSocket**: WebSocket connection management

## 🔐 Authentication

JWT-based authentication with endpoints:
```
POST /api/auth/register    # User registration
POST /api/auth/login       # User login
POST /api/auth/refresh     # Token refresh
GET  /api/auth/profile     # Get user profile
POST /api/auth/logout      # Logout
```

## 📊 Thresholds & Configuration

```python
DANGER_THRESHOLD = 0.72      # Emergency trigger threshold
WARNING_THRESHOLD = 0.50     # Family alert threshold
CAUTION_THRESHOLD = 0.30     # User caution threshold

# Audio weights
WEIGHTS = {
    'audio': 0.35,
    'visual': 0.25,
    'context': 0.20,
    'location': 0.20,
}

# Emergency keywords (multi-language)
KEYWORDS = ["tolong", "help", "bahaya", "minta tolong", ...]
```

## 🧪 Testing

```bash
cd backend

# Run tests
pytest tests/

# Specific test file
pytest tests/test_risk_engine.py -v

# With coverage
pytest --cov=app tests/
```

## 🔌 API Documentation

Full OpenAPI documentation available at:
```
http://localhost:8000/docs
http://localhost:8000/redoc
```

## 📦 Dependencies

### Backend
- FastAPI 0.109.0
- Uvicorn (ASGI server)
- Azure SDK (Speech, Vision, OpenAI, Maps, Cosmos DB, SQL, Communication Services)
- PyJWT (Authentication)
- Pydantic (Data validation)
- Scipy/Numpy (Audio processing)

### Mobile
- React Native 0.72
- Expo 49.0
- TypeScript 5.2
- React Navigation
- Axios (HTTP client)

### Development
- Pytest (Testing)
- Black (Code formatting)
- MyPy (Type checking)

## 🌍 Environment Variables

Create `.env` file in `backend/` with:
```env
# Environment
ENVIRONMENT=development
DEBUG=true

# JWT
JWT_SECRET_KEY=your-super-secret-key

# Azure Services
AZURE_SPEECH_KEY=xxx
AZURE_SPEECH_REGION=southeastasia
AZURE_OPENAI_KEY=xxx
AZURE_OPENAI_ENDPOINT=xxx
AZURE_MAPS_KEY=xxx
AZURE_COSMOS_CONNECTION_STRING=xxx
AZURE_COMM_CONNECTION_STRING=xxx
AZURE_NOTIF_HUB_CONNECTION_STRING=xxx

# Risk Engine
DANGER_THRESHOLD=0.72
WARNING_THRESHOLD=0.50

# Emergency
EMERGENCY_SMS_RECIPIENTS=62812345678,62887654321
EMERGENCY_CALL_NUMBER=112
```

## 🎯 Use Cases

### Scenario 1: Normal Evening Walk
1. User starts journey with destination
2. Risk score starts at 0.2 (safe area)
3. Real-time tracking sends location via WebSocket
4. Family receives live updates on dashboard

### Scenario 2: Suspicious Situation
1. Audio detects aggressive voices → audio_score increases
2. Computer vision detects poorly lit area → visual_score increases
3. Risk score calculated as 0.65 → WARNING level
4. Family receives alert notification
5. User can tap emergency to escalate

### Scenario 3: Emergency Trigger
1. User taps SOS button or speaks "tolong"
2. Emergency triggered → risk_score = 0.95
3. Simultaneous actions:
   - SMS sent to family
   - 112 emergency call initiated
   - Push notification to family
   - Location shared in real-time
4. Emergency services alerted with GPS coordinates

## 🤝 Contributing

Contributions welcome! Please:
1. Fork repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📄 License

MIT License - see LICENSE file for details

## 👥 Authors

SafeWalk AI Development Team

## 🙏 Acknowledgments

- Azure Cognitive Services for AI capabilities
- Picovoice for on-device keyword detection
- React Native & Expo communities
- Crime data providers

## 📞 Support

For issues, questions, or suggestions:
- GitHub Issues: [Report bug](https://github.com/safewalk/safewalk-ai/issues)
- Email: support@safewalk.ai
- Twitter: [@SafeWalkAI](https://twitter.com/safewalk-ai)

---

**Stay Safe, Walk Smart** 🛡️
