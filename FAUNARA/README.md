# FAUNARA - AI Animal Identification

FAUNARA is an intelligent animal identification system that uses Computer Vision and Generative AI (Google Gemini) to identify animals from images or describing attributes.

## Features

### 1. Image Classification
- **Upload or Capture**: Users can upload an animal image or capture one using the webcam.
- **AI Identification**: Uses Gemini Vision (model: `gemini-2.5-flash`) to identify the animal.
- **Dynamic Info**: Automatically retrieves habitat and fun facts for the identified animal.

### 2. Feature-Based Identification
- **Attribute Mode**: Users can enter physical attributes (Legs, Skin, Diet, Habitat).
- **AI Deduction**: The system deduces the most likely animal based on the description.

### 3. Learning Mode (Improve)
- **Database**: Stores identified animals in a local database (`animals.db`) for faster future retrieval (Hybrid Search with vector similarity).

## Setup

1. **Install Dependencies**:
   ```bash
   pip install flask python-dotenv google-generativeai numpy werkzeug
   ```

2. **Configure API Key**:
   - Create a `.env` file in the `backend/` folder.
   - Add your Gemini API Key:
     ```env
     GEMINI_API_KEY=your_api_key_here
     ```

3. **Run the Server**:
   ```bash
   cd backend
   python app.py
   ```

4. **Access the App**:
   - Open `frontend/index.html` in your browser (or via the served URL if hosted).

## Technologies
- **Backend**: Python (Flask)
- **AI**: Google Gemini (Pro/Flash)
- **Database**: SQLite
- **Frontend**: HTML/JS
