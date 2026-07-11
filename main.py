import os
import json
import pandas as pd
import numpy as np
import streamlit as st
from PIL import Image
from io import BytesIO

# try importing prediction helper
try:
    from predict import predict_image_bytes
except Exception as e:
    predict_image_bytes = None
    PRED_IMPORT_ERROR = str(e)
else:
    PRED_IMPORT_ERROR = None

# ---------------- LANGUAGE SUPPORT ----------------
try:
    from deep_translator import GoogleTranslator
    def translate(txt: str, lang: str) -> str:
        if not txt or lang == "en":
            return txt
        try:
            return GoogleTranslator(source="auto", target=lang).translate(txt)
        except Exception:
            return txt
except Exception:
    def translate(txt: str, lang: str) -> str:
        return txt

LANGS = {
    "English": "en",
    "हिन्दी (Hindi)": "hi",
    "বাংলা (Bengali)": "bn",
    "తెలుగు (Telugu)": "te",
    "தமிழ் (Tamil)": "ta",
    "मराठी (Marathi)": "mr",
    "ગુજરાતી (Gujarati)": "gu",
    "ಕನ್ನಡ (Kannada)": "kn",
    "മലയാളം (Malayalam)": "ml",
    "ਪੰਜਾਬੀ (Punjabi)": "pa",
    "ଓଡ଼ିଆ (Odia)": "or",
    "অসমীয়া (Assamese)": "as",
}

# ---------------- CONFIG ----------------
MODEL_FILE = "model/trained_plant_disease_model.keras"
CLASSES_JSON = "model/classes.json"

# ---------------- Load classes.json ----------------
CLASS_NAME = []
classes_error = None
if not os.path.exists(CLASSES_JSON):
    classes_error = f"classes.json not found at {CLASSES_JSON}"
else:
    try:
        with open(CLASSES_JSON, "r", encoding="utf-8") as f:
            class_dict = json.load(f)
        # build ordered list by numeric keys 0..N-1
        CLASS_NAME = [class_dict[str(i)] for i in range(len(class_dict))]
    except Exception as e:
        classes_error = f"Error loading classes.json: {e}"

# ---------------- SOLUTIONS (keep/update as needed) ----------------
# Extended with Rice and Sugarcane default recommendations
DEFAULT_SOLUTIONS = {
    # Corn
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot": (
        "**Problem**: Gray Leaf Spot caused by *Cercospora zeae-maydis*. Lesions reduce photosynthetic area.\n"
        "**Management**: Rotate with non-host crops (soybeans). Use resistant hybrids. Apply fungicides (azoxystrobin or pyraclostrobin) at tasseling if disease pressure is high.\n"
        "**Fertilizer**: Maintain balanced N-P-K. Avoid excess Nitrogen which promotes soft growth. **Recommendation**: Apply 20-20-20 balanced water-soluble fertilizer or Potassium Chloride (0-0-60) to boost resistance."
    ),
    "Corn_(maize)___Common_rust_": (
        "**Problem**: Common Rust caused by *Puccinia sorghi*. Pustules on leaves reduce vigor.\n"
        "**Management**: Plant resistant hybrids. Early planting helps avoid peak infection. Fungicides are rarely economic unless infection occurs very early (before tasseling).\n"
        "**Fertilizer**: Ensure adequate Potassium and Phosphorus. **Recommendation**: Foliar application of Potassium Nitrate (13-0-45) can harden leaf tissues against fungal penetration."
    ),
    "Corn_(maize)___Northern_Leaf_Blight": (
        "**Problem**: Northern Corn Leaf Blight (NCLB). Large cigar-shaped lesions causing significant yield loss.\n"
        "**Management**: Use resistant varieties. Manage crop residue (plow under). Apply mancozeb or propiconazole if lesions appear before silking.\n"
        "**Fertilizer**: Correct Potassium deficiency. **Recommendation**: Pre-plant Muriate of Potash (0-0-60). Avoid high Nitrogen bursts late in the season."
    ),
    "Corn_(maize)___healthy": (
        "**Status**: Healthy Corn plant.\n"
        "**Management**: Continue preventative scouting for pests like stem borers/armyworms. Keep field weed-free.\n"
        "**Fertilizer**: Standard maintenance. **Recommendation**: Side-dress with Urea (46-0-0) if plants are pale, or use a balanced 19-19-19 foliar spray to maintain vigor."
    ),

    # Potato
    "Potato___Early_blight": (
        "**Problem**: Early Blight caused by *Alternaria solani*. Target-board concentric rings on leaves.\n"
        "**Management**: Rotate crops (3-4 years). Use certified seed. Apply protectant fungicides (chlorothalonil, mancozeb) starting at flowering.\n"
        "**Fertilizer**: maintain vigor; stressed plants are more susceptible. **Recommendation**: Ensure adequate Nitrogen and lower Phosphorus. Apply Calcium Nitrate (15.5-0-0 + 19% Ca) to strengthen cell walls."
    ),
    "Potato___Late_blight": (
        "**Problem**: Late Blight (*Phytophthora infestans*). Rapidly spreading water-soaked spots. **Emergency**: Can destroy crop in days.\n"
        "**Management**: Eliminate cull piles. Use resistant varieties. Apply systemic fungicides (metalaxyl, cymoxanil) immediately. Destroy infected haulms before harvest.\n"
        "**Fertilizer**: avoid lush growth. **Recommendation**: Reduce Nitrogen application. Apply Foliar Phosphite (0-30-20) which has fungistatic properties against Oomycetes."
    ),
    "Potato___healthy": (
        "**Status**: Healthy Potato plant.\n"
        "**Management**: Hill soil around base to prevent tuber greening. Monitor for beetles/aphids.\n"
        "**Fertilizer**: Tuber bulking stage requires Potassium. **Recommendation**: Apply Potassium Sulfate (0-0-50) or a balanced potato mix (10-20-20) for optimal tuber size."
    ),

    # Tomato
    "Tomato___Bacterial_spot": (
        "**Problem**: Bacterial Spot (*Xanthomonas*). Small dark spots on leaves and fruits.\n"
        "**Management**: Use pathogen-free seeds/transplants. Avoid overhead irrigation. Copper bactericides + Mancozeb can suppress spread.\n"
        "**Fertilizer**: Avoid high Nitrogen. **Recommendation**: Calcium helps disease resistance. Apply Calcium Nitrate or Gypsum. Use balanced 10-10-10 slow release."
    ),
    "Tomato___Early_blight": (
        "**Problem**: *Alternaria solani*. Bullseye lesions on lower leaves, yellowing.\n"
        "**Management**: Stake and prune plants to improve airflow. Mulch soil to prevent spore splash. Apply chlorothalonil or copper fungicides.\n"
        "**Fertilizer**: Old/stressed plants are weak. **Recommendation**: Side-dress with Calcium Nitrate to keep vigor without excessive vegetative growth. Application of Potassium encourages strong stalks."
    ),
    "Tomato___Late_blight": (
        "**Problem**: *Phytophthora infestans*. Greasy greyish lesions. **Highly Destructive**.\n"
        "**Management**: Immediate removal of infected plants (bag them, do not compost). Apply preventative fungicides (chlorothalonil) on healthy plants.\n"
        "**Fertilizer**: **Recommendation**: Avoid heavy Nitrogen. Apply micronutrients (Mg, Mn) and Phosphite-based fertilizers to boost systemic acquired resistance."
    ),
    "Tomato___Leaf_Mold": (
        "**Problem**: *Passalora fulva*. Yellow spots on upper leaf, olive-green fuzz on underside. Common in greenhouses.\n"
        "**Management**: Reduce humidity (ventilation). Water at base. Fungicides: copper or chlorothalonil.\n"
        "**Fertilizer**: Calcium deficiency can worsen susceptibility. **Recommendation**: Calcium spray and balanced 20-20-20. Ensure adequate Potassium."
    ),
    "Tomato___Septoria_leaf_spot": (
        "**Problem**: *Septoria lycopersici*. Small circular spots with grey centers. Defoliates lower leaves.\n"
        "**Management**: Remove lower 6 inches of leaves. Mulch base. Apply fungicide on a 7-10 day schedule.\n"
        "**Fertilizer**: **Recommendation**: Use a fertilizer ensuring high Potassium (e.g., Tomato-tone 3-4-6). Potassium helps in stomatal regulation and stress tolerance."
    ),
    "Tomato___Spider_mites Two-spotted_spider_mite": (
        "**Problem**: Tiny mites sucking sap. Leaves turn speckled yellow/bronze and may have webbing.\n"
        "**Management**: Spray strong jet of water to dislodge. Use Neem oil or insecticidal soap. Introduction of predatory mites (*Phytoseiulus persimilis*).\n"
        "**Fertilizer**: Mites love stressed, dusty plants. **Recommendation**: Keep plants well-watered. Avoid excessive Nitrogen which attracts sap-suckers. Seaweed extract spray can reduce stress."
    ),
    "Tomato___Target_Spot": (
        "**Problem**: *Corynespora cassiicola*. Large zonate lesions (targets) on leaves/fruit.\n"
        "**Management**: Remove infected plant parts. Improve airflow. Fungicides: azoxystrobin or chlorothalonil.\n"
        "**Fertilizer**: **Recommendation**: Maintain optimal Calcium levels. Use Calcium Nitrate side dressing. Ensure pH is 6.0-6.8 for nutrient availability."
    ),
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": (
        "**Problem**: TYLCV transmited by Whiteflies. Leaves curl upward, plants stunted. No fruit set.\n"
        "**Management**: Control Whiteflies (sticky traps, imidacloprid if non-organic, Neem oil). Remove infected plants immediately. Use resistant varieties (e.g., Tycoon).\n"
        "**Fertilizer**: Virus-infected plants cannot be cured by fertilizer, but keeping healthy plants vigorous helps. **Recommendation**: Foliar micronutrient blend (Zn, B, Mn) + Seaweed extract."
    ),
    "Tomato___Tomato_mosaic_virus": (
        "**Problem**: TMV. Mottled light/dark green leaves. Mechanically transmitted (hands, tools, tobacco).\n"
        "**Management**: Wash hands (milk destroys virus). Disinfect tools with 10% bleach. Remove infected plants. Do not smoke near plants.\n"
        "**Fertilizer**: **Recommendation**: Ensuring adequate Magnesium and Iron can mask symptoms, but will not cure. Use a complete micronutrient fertilizer."
    ),
    "Tomato___healthy": (
        "**Status**: Healthy Tomato plant.\n"
        "**Management**: Prune suckers to focus energy. Tie to stakes/trellis.\n"
        "**Fertilizer**: Heavy feeder. **Recommendation**: Alternating Calcium Nitrate and 4-18-38 Tomato Fertilizer weekly. Add Epsom salts (Magnesium) (1 tbsp/gallon) once a month."
    ),

    # Rice
    "rice_Bacterial Leaf Blight": (
        "**Problem**: *Xanthomonas oryzae*. Water-soaked streaks on leaf edges, turning yellow/white.\n"
        "**Management**: Use resistant varieties (e.g., IR64). Drain field if severe. Avoid nitrogen splitting during outbreaks.\n"
        "**Fertilizer**: Excess Nitrogen worsens this. **Recommendation**: Reduce Urea. Apply Muriate of Potash (60 kg/ha) to increase cell wall resistance. Zinc Sulfate (25 kg/ha) basal application helps."
    ),
    "rice_Brown Spot": (
        "**Problem**: *Cochliobolus miyabeanus*. Oval brown spots. Often linked to poor soil.\n"
        "**Management**: Improve soil fertility. Seed treatment with carbendazim.\n"
        "**Fertilizer**: Indicates Potassium/Manganese deficiency. **Recommendation**: Apply Potash (K2O). Correct Silicon deficiency using Calcium Silicate slag (2 t/ha) to toughen leaves."
    ),
    "rice_Healthy Rice Leaf": (
        "**Status**: Healthy Rice plant.\n"
        "**Management**: Maintain water level (3-5 cm). Weed control.\n"
        "**Fertilizer**: **Recommendation**: Standard N-P-K recommendation (e.g., 100:50:50 kg/ha split dose). Apply Zinc Sulfate if soil is zinc-deficient."
    ),
    "rice_Leaf Blast": (
        "**Problem**: *Magnaporthe oryzae*. Diamond-shaped lesions. devastating.\n"
        "**Management**: Flood the field (blast likes dry soil). resistant varieties. Tricyclazole or Isoprothiolane fungicide.\n"
        "**Fertilizer**: High Nitrogen promotes Blast. **Recommendation**: Stop Nitrogen top-dressing immediately. Apply Silicon fertilizers to harden the cuticle."
    ),
    "rice_Leaf scald": (
        "**Problem**: *Monographella albescens*. Zonate banding on leaf tips.\n"
        "**Management**: Avoid high plant density. Clean cultivation. Fungicides like benomyl.\n"
        "**Fertilizer**: **Recommendation**: Balanced fertilization. Avoid Nitrogen excess at late tillering. Apply Potassium to boost immunity."
    ),
    "rice_Sheath Blight": (
        "**Problem**: *Rhizoctonia solani*. Snake-skin patterns near water line.\n"
        "**Management**: Drain field for a few days. Apply Azoxystrobin or Validamycin.\n"
        "**Fertilizer**: Associated with high Nitrogen and dense canopy. **Recommendation**: Split Nitrogen applications. Use Neem-coated Urea to slow release. Add Potash."
    ),

    # Sugarcane
    "sugarcane__Yellow": (
        "**Problem**: Sugarcane Yellow Leaf Virus (SCYLV) or nutritional deficiency. Mid-rib yellowing.\n"
        "**Management**: Use disease-free seed cane. Control aphid vectors. If genetic, replace variety.\n"
        "**Fertilizer**: Rule out Iron/Magnesium deficiency first. **Recommendation**: Foliar spray of Ferrous Sulfate (0.5%) + Citric acid. Apply Ammonium Sulfate if S-deficient."
    ),
    "sugarcane_Healthy": (
        "**Status**: Healthy Sugarcane.\n"
        "**Management**: Weed control, earthing up, trash mulching.\n"
        "**Fertilizer**: **Recommendation**: Heavy Nitrogen feeder. 150-250 kg N/ha in split doses. Apply Phosphorus (DAP) at planting and Potash at earthing up."
    ),
    "sugarcane_Mosaic": (
        "**Problem**: Viral mosaic pattern. Transmitted by aphids/infected setts.\n"
        "**Management**: Rogue out (dig up) infected clumps. Use heat-treated seed cane. Resistant varieties (e.g., Co 86032).\n"
        "**Fertilizer**: **Recommendation**: Maintain vigorous growth with balanced N-P-K. Zinc application (Zinc Sulfate 25kg/ha) helps in auxin production and internode elongation."
    ),
    "sugarcane_RedRot": (
        "**Problem**: *Colletotrichum falcatum*. 'Cancer of Sugarcane'. Red tissues inside stalk with white spots.\n"
        "**Management**: Crop rotation (2-3 years) with rice/green manure. Use moist hot air treated setts. Avoid water stagnation.\n"
        "**Fertilizer**: **Recommendation**: Avoid excess Nitrogen which softens stalks. High Potassium (60-80 kg/ha) increases resistance. Application of Trichoderma viride in soil helps."
    ),
    "sugarcane_Rust": (
        "**Problem**: *Puccinia melanocephala*. Orange/brown pustules on leaves.\n"
        "**Management**: Plant resistant varieties. Propiconazole or Mancozeb spray if severe.\n"
        "**Fertilizer**: **Recommendation**: Avoid high Nitrogen levels which promote succulent leaves prone to rust. Ensure sufficient Potassium."
    ),
}

# Merge default solutions into Sol (so missing items still map)
Sol = DEFAULT_SOLUTIONS

# ---------------- UI ----------------
st.set_page_config(page_title="EcoVision", layout="centered")
st.sidebar.title("EcoVision")
app_mode = st.sidebar.selectbox("Select Page", ["DISEASE RECOGNITION"])

lang_name = st.sidebar.selectbox("Language", list(LANGS.keys()), index=0)
LANG = LANGS[lang_name]

st.title("EcoVision – Crop Disease Detection")

# Show helpful errors if model/classes/predict module not available
if PRED_IMPORT_ERROR:
    st.error("Prediction module import failed. Check predict.py.")
    st.exception(PRED_IMPORT_ERROR)
elif not os.path.exists(MODEL_FILE):
    st.error(f"Trained model not found at: {MODEL_FILE}")
    st.info("Train the model (python train.py) and place the saved model at the path above.")
elif classes_error:
    st.error(classes_error)
else:
    # main app
    if app_mode == "DISEASE RECOGNITION":
        st.header(translate("DISEASE RECOGNITION", LANG))

        up = st.file_uploader(translate("Upload Leaf Image:", LANG),
                              type=["jpg", "jpeg", "png"])

        if up is not None:
            # read bytes once and show image from bytes (so predict.py can use same bytes)
            img_bytes = up.read()
            try:
                st.image(img_bytes, use_container_width=True)
            except Exception:
                # fallback to PIL display if direct bytes fail
                pil_img = Image.open(BytesIO(img_bytes)).convert("RGB")
                st.image(pil_img, use_container_width=True)

            # Predict button
            if st.button(translate("Predict", LANG)):
                with st.spinner(translate("Analyzing image...", LANG)):
                    try:
                        # call prediction from predict.py which handles model/classes and preprocessing
                        label, conf = predict_image_bytes(img_bytes)
                        # safety checks
                        if not isinstance(label, str):
                            label = str(label)
                        st.success(translate(f"Prediction: {label}", LANG))
                        st.info(translate(f"Confidence: {conf*100:.2f}%", LANG))

                        st.subheader(translate("Recommended Solution", LANG))
                        st.write(translate(Sol.get(label, "No remedy available."), LANG))

                    except ValueError as ve:
                        st.error(str(ve))
                    except Exception as e:
                        st.error("Prediction failed. See details below:")
                        st.exception(e)

# (optional) expose solutions.csv download
if CLASS_NAME:
    def solutions_csv_bytes():
        df = pd.DataFrame({"disease": CLASS_NAME,
                           "solution": [Sol.get(c, "") for c in CLASS_NAME]})
        return df.to_csv(index=False).encode("utf-8")

    st.sidebar.download_button("Download solutions.csv",
                               data=solutions_csv_bytes(),
                               file_name="solutions.csv",
                               mime="text/csv")
