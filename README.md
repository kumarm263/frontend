# 🌱 EcoVision – AI-Powered Smart Farming Assistant

EcoVision is an AI-powered smart agriculture platform designed to help rural farmers diagnose crop diseases, optimize fertilizer usage, check local weather forecasts, and consult a multilingual voice-enabled AI assistant. By providing real-time, accessible, and eco-friendly recommendations, EcoVision aims to reduce chemical overuse, improve crop yields, and promote sustainable farming practices.

---

## 🌟 Key Features

### 🌾 AI-Powered Crop Disease & Pest Recognition
*   **Deep Learning Classifier:** Uses a custom-trained **MobileNetV2** Convolutional Neural Network (CNN) to classify crop leaf images into 28 different categories (healthy and diseased).
*   **Robust Image Validation:** Features a pre-validation layer using standard ImageNet MobileNetV2 to confirm the uploaded image is indeed a plant leaf, automatically rejecting invalid photos (e.g. people, cars, electronics, buildings).
*   **Confidence Thresholding:** Imposes a strict **70% confidence threshold** to filter out ambiguous images and ensure highly reliable predictions.
*   **Actionable Solutions:** Automatically displays the scientific name of the problem, crop rotation tips, and organic/chemical remedy recommendations.

### 🧪 Fertilizer Optimization
*   Recommends balanced N-P-K (Nitrogen, Phosphorus, Potassium) ratios based on crop type and observed health.
*   Guides farmers on organic alternatives like Neem-coated urea, bio-fertilizers, and compost to prevent soil degradation.

### ☀️ Real-Time Weather Forecasting
*   Utilizes the browser's **Geolocation API** to detect the farmer's location.
*   Integrates with the free, public **Open-Meteo API** to display real-time weather metrics (temperature, humidity, wind speed, visibility) and a 5-day daily forecast tailored for agricultural planning.

### 🎙️ Multilingual AI Farming Chatbot
*   **Powered by Gemini LLM:** Integrates the Google Gemini Flash API (`gemini-1.5-flash` / `gemini-2.0-flash` with dynamic fallback) with a specialized agricultural context base.
*   **Speech Recognition:** Features a hands-free **Speech-to-Text** mode utilizing the Web Speech API (`SpeechRecognition`) for farmers who prefer voice inputs.
*   **Voice Playback:** Incorporates a read-aloud feature powered by **Text-to-Speech** (`SpeechSynthesis`) to play back the bot's responses.
*   **Multilingual Support:** Fully supports query input and audio responses in regional Indian languages including English, Hindi (हिंदी), Tamil (தமிழ்), Telugu (తెలుగు), Marathi (ಮರಾಠಿ), Gujarati (ગુજરાતી), and Kannada (ಕನ್ನಡ).

---

## 📂 Project Structure

```text
EcoVision-SDMCET/
├── backend/
│   ├── dataset/                          # Local image directories for training
│   ├── model/
│   │   ├── classes.json                  # Class index to string mapping (28 classes)
│   │   └── plant_disease_mobilenetv2.h5  # Custom trained CNN model
│   ├── main.py                           # Streamlit crop disease classification app
│   ├── server.py                         # FastAPI backend for Gemini Chatbot
│   ├── predict.py                        # Preprocessing, validation & inference logic
│   ├── train.py                          # MobileNetV2 transfer learning script
│   └── requirements.txt                  # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   │   ├── Home.tsx                  # Landing page
│   │   │   ├── Chatbot.tsx               # AI chatbot with STT, TTS, & local fallback
│   │   │   ├── Weather.tsx               # Geolocation-based weather forecast
│   │   │   └── StreamlitRedirect.tsx     # Handles routing to the Streamlit app
│   │   ├── App.tsx                       # Main entry and React Router configuration
│   │   └── index.css                     # Tailwind CSS entry
│   └── package.json                      # Node dependencies (Vite, Tailwind, shadcn)
├── create_presentation.py                # Compiles the pptx slide deck
└── EcoVision_Presentation.pptx           # PPTX presentation file
```

---

## 🌾 Supported Crops & Diseases
The deep learning classification model currently supports diagnosing the following **28 classes** across **5 crops**:

| Crop | Class / Disease Name | Description / Remedy Info |
| :--- | :--- | :--- |
| **Corn (Maize)** | `Gray Leaf Spot` | Caused by *Cercospora zeae-maydis*. Managed via crop rotation and balanced N-P-K. |
| | `Common Rust` | Caused by *Puccinia sorghi*. Plant resistant hybrids and use potassium nitrate. |
| | `Northern Leaf Blight` | Large cigar-shaped lesions. Apply Silicon fertilizers to harden cuticles. |
| | `Healthy` | Keep field weed-free, scout for stem borers/armyworms. |
| **Potato** | `Early Blight` | Concentric rings caused by *Alternaria solani*. Rotate crops; apply protectant fungicides. |
| | `Late Blight` | Caused by *Phytophthora infestans*. EMERGENCY condition, destroy haulms. |
| | `Healthy` | Hill soil around base to prevent tuber greening. |
| **Tomato** | `Bacterial Spot` | Small spots caused by *Xanthomonas*. Avoid overhead watering; apply copper. |
| | `Early Blight` | Stake and prune lower leaves. Mulch to prevent spore splash. |
| | `Late Blight` | Greasy water-soaked lesions. Remove infected plants immediately. |
| | `Leaf Mold` | Yellow spots with underside fuzz. Improve ventilation; water base. |
| | `Septoria Leaf Spot` |defoliation from bottom up. Apply chlorothalonil. |
| | `Spider Mites` | Speckled yellow leaves with webbing. Spray water jet or use Neem oil. |
| | `Target Spot` | Target-like spots. Prune suckers and manage Calcium levels. |
| | `Yellow Leaf Curl Virus` | Curled leaves; spread by Whiteflies. Use sticky traps and Neem oil. |
| | `Mosaic Virus` | Mottled leaves; highly contagious. Clean tools with bleach/soap. |
| | `Healthy` | Heavy feeder. Side-dress with Calcium Nitrate. |
| **Rice** | `Bacterial Leaf Blight` | Water-soaked streaks on edges. Avoid excess Nitrogen; apply Potash. |
| | `Brown Spot` | Oval brown spots. Often signals Potassium or Silicon deficiency. |
| | `Leaf Blast` | Diamond lesions. Flood fields; apply Tricyclazole or Silicon. |
| | `Leaf Scald` | Zonate tip banding. Keep foliage dry and space crops. |
| | `Sheath Blight` | Snake-skin patterns near water line. Split Nitrogen application. |
| | `Healthy` | Maintain water levels at 3-5 cm. |
| **Sugarcane**| `Mosaic` | Viral patterns spread by aphids. Rogue out clumps; use heat-treated seed. |
| | `Red Rot` | Red stalks internally. Cancer of sugarcane. Avoid water logging. |
| | `Rust` | Orange/brown pustules. Ensure adequate Potassium levels. |
| | `Yellow Leaf` | Mid-rib yellowing. Foliar spray Ferrous Sulfate to treat deficiency. |
| | `Healthy` | Standard weed control and heavy Nitrogen top-dress. |

---

## 🛠️ Technology Stack

*   **Frontend SPA:** React.js (v18), Vite, TypeScript, Tailwind CSS, shadcn/ui (Radix primitives), Lucide React.
*   **Disease recognition portal:** Streamlit (Python web dashboard).
*   **Chatbot Backend:** FastAPI + Uvicorn + Pydantic.
*   **Deep Learning Framework:** TensorFlow 2.x & Keras (for CNN model training & inference).
*   **AI API:** Google Gemini Generative AI SDK (`google-generativeai`).
*   **Translation Engine:** `deep-translator` (Google Translate wrapper).
*   **Data Processing:** Pandas, NumPy, Pillow (PIL), OpenCV-Python.

---

## 🚀 Installation & Setup

Follow these steps to run the complete EcoVision stack locally:

### Prerequisites
*   **Node.js** (v18+) or **Bun** installed.
*   **Python** (3.10+) installed.
*   A **Gemini API Key** from Google AI Studio.

---

### Step 1: Set up the Python Backend

1.  Navigate to the `backend/` directory:
    ```bash
    cd backend
    ```
2.  Create and activate a virtual environment:
    ```bash
    # On Windows
    python -m venv venv
    venv\Scripts\activate

    # On macOS/Linux
    python3 -m venv venv
    source venv/bin/activate
    ```
3.  Install all backend python packages:
    ```bash
    pip install -r requirements.txt
    ```
4.  Configure environment variables. Copy `.env.example` to `.env` and fill in your Gemini API key:
    ```env
    GEMINI_API_KEY=your_actual_gemini_api_key_here
    ```
5.  Start the FastAPI chatbot server:
    ```bash
    python server.py
    ```
    The FastAPI API will be available at `http://localhost:8000`.

6.  In a separate terminal (with environment activated), launch the Streamlit app:
    ```bash
    streamlit run main.py
    ```
    The Streamlit app will be available at `http://localhost:8501`.

---

### Step 2: Set up the React Frontend

1.  Navigate to the `frontend/` directory:
    ```bash
    cd ../frontend
    ```
2.  Install dependencies:
    ```bash
    npm install
    # OR if using Bun
    bun install
    ```
3.  Configure the environment variable. Copy `.env.example` to `.env` and point to the Streamlit app:
    ```env
    VITE_STREAMLIT_URL=http://localhost:8501
    ```
4.  Start the development server:
    ```bash
    npm run dev
    # OR if using Bun
    bun run dev
    ```
    The main React application will be active at `http://localhost:8080` (or the port specified in terminal).

---

## 📈 Model Training
If you want to re-train the image classification model:
1.  Place your class-labeled image folders inside `backend/dataset/`.
2.  Ensure you are in the `backend/` directory with virtual environment active.
3.  Run the training script:
    ```bash
    python train.py
    ```
    *This runs transfer learning using MobileNetV2 with ImageNet starting weights for 25 epochs. The finalized model and class mapping JSON will be saved directly into `backend/model/`.*

---

## 📊 Slide Deck Presentation
EcoVision contains an automated slide compiler to generate presentation slides:
1.  From the project root, run:
    ```bash
    python create_presentation.py
    ```
2.  This generates a PowerPoint file named `EcoVision_Presentation.pptx` summarizing the Problem Statement, Solution, Tech Stack, Key Features, and Future Scope of the project.