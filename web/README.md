# Connect Agent Web UI

Internal React-based web interface for the Connect Activity & Feedback Intelligence Agent.

## Features

- **Peer Feedback Generation**: Generate anonymous feedback packets from raw text
- **Feedback for Others**: Create structured feedback about specific individuals
- **Activity Extraction**: Extract and structure activities from various sources (Teams, Email, ICM, etc.)

## Setup

1. Install dependencies:
   ```bash
   cd web
   npm install
   ```

2. Configure API endpoint:
   Create a `.env` file in the `web` directory:
   ```
   REACT_APP_API_BASE_URL=http://localhost:8000
   REACT_APP_API_KEY=your-api-key-here
   ```

3. Start the development server:
   ```bash
   npm start
   ```

4. Open [http://localhost:3000](http://localhost:3000) in your browser

## Building for Production

```bash
npm run build
```

This builds the app for production to the `build` folder.

## API Integration

The web UI communicates with the FastAPI backend running on port 8000. Make sure the backend is running before using the web interface.

### Required API Endpoints

- `POST /api/feedback/packet` - Generate feedback packets
- `POST /api/activity/extract` - Extract structured activities
- `GET /api/user/me` - Get current user info

## Authentication

The UI uses API key authentication. Configure the API key in the environment variables or it will default to 'dev-key' for development.