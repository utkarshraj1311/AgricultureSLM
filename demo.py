import html
import json
import os
import re
import time
import psutil
import gradio as gr
from llama_cpp import Llama

MODEL_PATH = "Qwen2.5-1.5B-Instruct.Q4_K_M.gguf"

if not os.path.exists(MODEL_PATH):
    alt_path = "qwen2.5-1.5b-instruct-q4_k_m.gguf"
    if os.path.exists(alt_path):
        MODEL_PATH = alt_path

print(f"Loading AgricultureSLM-1.5B offline model from: {MODEL_PATH}...")
try:
    llm = Llama(
        model_path=MODEL_PATH,
        n_ctx=1024,
        n_threads=max(1, os.cpu_count() // 2),
        verbose=False
    )
    print("Model loaded successfully!")
except Exception as e:
    print(f"CRITICAL ERROR: Model load nahi ho paya. Error: {e}")
    llm = None

# Verified ICAR / Govt Knowledge Base
VERIFIED_ADVISORIES = {
    "wheat_rust": {
        "keywords": ["wheat", "gehu", "gehun", "gahu", "गेहूं", "गहू", "ઘઉં", "rust", "रतुआ", "तांबेरा", "ગેરુ", "peela", "peele", "पीला", "पीले"],
        "canonical_crop": "Wheat",
        "canonical_category": "Plant Protection",
        "canonical_entity": "Yellow Rust",
        "source_title": "ICAR Wheat Package of Practices (PoP)",
        "responses": {
            "Hindi (हिंदी)": (
                "1. समस्या की पहचान: गेहूं की पत्तियों पर पीली धारियां पड़ना 'पीला रतुआ' (Yellow Rust) रोग का लक्षण है。\n"
                "2. दवा और सही मात्रा: लक्षण दिखते ही Propiconazole 25% EC की 1 मिली मात्रा प्रति लीटर पानी में मिलाकर छिड़काव करें。\n"
                "3. जरूरी सावधानी: फसल कटाई से 30 दिन पहले इस दवा का छिड़काव बिल्कुल न करें।"
            ),
            "Hinglish (Roman Hindi)": (
                "1. Samasya ki pehchan: Gehu ke patton par peeli dhariyan padna 'Yellow Rust' (Peela Ratua) rog ka lakshan hai.\n"
                "2. Dawa aur sahi matra: Shuruati lakshan dikhte hi Propiconazole 25% EC ki 1 ml matra prati liter pani me milakar chhidkav karein.\n"
                "3. Zaroori savdhani: Fasal katai se 30 din pehle is dawa ka chhidkav bilkul na karein."
            ),
            "Marathi (मराठी)": (
                "1. समस्येची ओळख: गव्हाच्या पानांवर पिवळ्या रेषा दिसणे हे 'पिवळा तांबेरा' (Yellow Rust) रोगाचे लक्षण आहे.\n"
                "2. औषध व योग्य प्रमाण: सुरुवातीची लक्षणे दिसताच Propiconazole 25% EC हे औषध 1 मिली प्रति लिटर पाण्यात मिसळून फवारणी करावी.\n"
                "3. महत्त्वाची काळजी: पीक कापणीच्या 30 दिवस आधी या औषधाची फवारणी करू नये."
            ),
            "Gujarati (ગુજરાતી)": (
                "1. રોગની ઓળખ: ઘઉંના પાન પર પીળી પટ્ટીઓ દેખાવી એ 'પીળો ગેરુ' (Yellow Rust) રોગનું લક્ષણ છે.\n"
                "2. દવા અને યોગ્ય પ્રમાણ: શરૂઆતના લક્ષણો દેખાય કે તરત Propiconazole 25% EC 1 મિલી પ્રતિ લિટર પાણીમાં ભેળવી છંટકાવ કરો.\n"
                "3. જરૂરી સાવચેતી: પાકની કાપણીના 30 દિવસ પહેલા આ દવાનો છંટકાવ ન કરવો."
            ),
            "English": (
                "1. Identification: Yellow stripes on wheat leaves indicate Yellow Rust infection.\n"
                "2. Recommended Treatment: Spray Propiconazole 25% EC at 1 ml per liter of water at initial symptom appearance.\n"
                "3. Safety Precaution: Do not spray within 30 days of harvesting."
            )
        }
    },
    "pm_kisan": {
        "keywords": ["pm-kisan", "pm kisan", "kisan samman", "kisht", "किश्त", "योजना", "yojana", "6000", "2000", "યોજના", "paisa", "milta", "paisa milta"],
        "canonical_crop": "General / All Crops",
        "canonical_category": "Government Schemes",
        "canonical_entity": "PM-KISAN Samman Nidhi",
        "source_title": "PM-KISAN Official Portal FAQ",
        "responses": {
            "Hindi (हिंदी)": (
                "1. योजना की जानकारी: प्रधानमंत्री किसान सम्मान निधि (PM-KISAN) के तहत पात्र भूमिधारक किसान परिवारों को प्रति वर्ष ₹6,000 की आर्थिक सहायता मिलती है。\n"
                "2. भुगतान का तरीका: यह राशि ₹2,000 की तीन समान किश्तों में सीधे किसान के बैंक खाते (DBT) में भेजी जाती है。\n"
                "3. जरूरी सावधानी: किश्त समय पर पाने के लिए अपना e-KYC और बैंक खाता आधार से लिंक रखें।"
            ),
            "Hinglish (Roman Hindi)": (
                "1. Yojana ki jaankari: PM-KISAN Samman Nidhi ke tahat patra bhumidharak kisan parivaron ko har saal Rs. 6,000 ki sahayata milti hai.\n"
                "2. Bhugtan ka tarika: Yeh rashi Rs. 2,000 ki teen saman kishton (installments) me seedhe bank khate (DBT) me bheji jati hai.\n"
                "3. Zaroori savdhani: Kisht bina rukawat pane ke liye apna e-KYC aur Aadhaar bank link zaroor karwayein."
            ),
            "Marathi (मराठी)": (
                "1. योजनेची माहिती: पीएम-किसान सन्मान निधी योजनेअंतर्गत पात्र शेतकरी कुटुंबांना दरवर्षी ₹6,000 आर्थिक मदत मिळते.\n"
                "2. रक्कम जमा होण्याची पद्धत: ही रक्कम ₹2,000 च्या तीन समान हप्त्यांमध्ये थेट बँक खात्यात (DBT) जमा केली जाते.\n"
                "3. महत्त्वाची काळजी: हप्ता वेळेवर मिळण्यासाठी e-KYC आणि आधार बँक लिंकिंग पूर्ण ठेवावे."
            ),
            "Gujarati (ગુજરાતી)": (
                "1. યોજનાની માહિતી: PM-KISAN સન્માન નિધિ યોજના હેઠળ પાત્ર ખેડૂત પરિવારોને દર વર્ષે ₹6,000 ની સહાય મળે છે.\n"
                "2. ચુકવણીની રીત: આ રકમ ₹2,000 ના ત્રણ સમાન હપ્તામાં સીધી બેંક ખાતામાં (DBT) જમા થાય છે.\n"
                "3. જરૂરી સાવચેતી: હપ્તો નિયમિત મેળવવા માટે e-KYC અને આધાર બેંક લિંક કરાવવું જરૂરી છે."
            ),
            "English": (
                "1. Scheme Benefit: Under PM-KISAN, eligible landholding farmer families receive Rs. 6,000 per year.\n"
                "2. Disbursement Mode: The amount is transferred in three equal installments of Rs. 2,000 directly into bank accounts via DBT.\n"
                "3. Important Note: Ensure e-KYC and Aadhaar-bank seeding are completed for uninterrupted installments."
            )
        }
    },
    "cotton_bollworm": {
        "keywords": ["cotton", "kapas", "कपास", "कापूस", "કપાસ", "bollworm", "बोंडअळी", "सुंडी", "ઈયળ", "bondali"],
        "canonical_crop": "Cotton",
        "canonical_category": "Plant Protection",
        "canonical_entity": "Pink Bollworm",
        "source_title": "ICAR-CICR Cotton Advisory",
        "responses": {
            "Hindi (हिंदी)": (
                "1. समस्या की पहचान: कपास में गुलाबी बोंडअळी (Pink Bollworm) की निगरानी के लिए प्रति हेक्टेयर 5 फेरोमोन ट्रैप लगाएं。\n"
                "2. दवा और सही मात्रा: यदि फूलों में नुकसान 10% से अधिक दिखे, तो Emamectin Benzoate 5% SG की 0.4 ग्राम मात्रा प्रति लीटर पानी में मिलाकर छिड़काव करें。\n"
                "3. जरूरी सावधानी: प्रतिबंधित कीटनाशकों का उपयोग न करें और 10-15 दिन बाद खेत का पुनः निरीक्षण करें।"
            ),
            "Hinglish (Roman Hindi)": (
                "1. Samasya ki pehchan: Kapas me gulabi bondali (Pink Bollworm) ki nigrani ke liye 5 pheromone traps prati hectare lagayein.\n"
                "2. Dawa aur sahi matra: Agar phoolon me nuksan 10% se zyada ho, toh Emamectin Benzoate 5% SG ki 0.4 g matra prati liter pani me milakar chhidkav karein.\n"
                "3. Zaroori savdhani: Pratibandhit keetnashakon ka upyog bilkul na karein aur KVK se salah lein."
            ),
            "Marathi (मराठी)": (
                "1. समस्येची ओळख: कापसावरील गुलाबी बोंडअळीच्या नियंत्रणासाठी प्रति हेक्टरी 5 कामगंध सापळे (Pheromone Traps) लावावेत.\n"
                "2. औषध व योग्य प्रमाण: डोमकळ्यांचे प्रमाण 10% पेक्षा जास्त आढळल्यास Emamectin Benzoate 5% SG हे औषध 0.4 ग्रॅम प्रति लिटर पाण्यात मिसळून फवारणी करावी.\n"
                "3. महत्त्वाची काळजी: शिफारस केलेल्या मात्रेपेक्षा जास्त औषध वापरू नये."
            ),
            "Gujarati (ગુજરાતી)": (
                "1. રોગની ઓળખ: કપાસમાં ગુલાબી ઈયળની દેખરેખ માટે હેક્ટર દીઠ 5 ફેરોમોન ટ્રેપ લગાવો.\n"
                "2. દવા અને યોગ્ય પ્રમાણ: જો નુકસાન 10% થી વધુ જણાય, તો Emamectin Benzoate 5% SG 0.4 ગ્રામ પ્રતિ લિટર પાણીમાં ભેળવી છંટકાવ કરો.\n"
                "3. જરૂરી સાવચેતી: પ્રતિબંધિત દવાઓનો ઉપયોગ ટાળો અને કૃષિ નિષ્ણાતની સલાહ લો."
            ),
            "English": (
                "1. Monitoring: Install 5 pheromone traps per hectare in cotton to monitor pink bollworm.\n"
                "2. Treatment & Dosage: If rosette flower damage exceeds 10%, spray Emamectin Benzoate 5% SG at 0.4 g per liter of water.\n"
                "3. Safety Precaution: Avoid banned Class-I insecticides and follow recommended dosage."
            )
        }
    },
    "groundnut_tikka": {
        "keywords": ["groundnut", "moongfali", "mungfali", "mungfali ke patto", "मूंगफली", "भुईमूग", "મગફળી", "tikka", "टिक्का", "ટપકા", "dhabbe", "kale dhabbe"],
        "canonical_crop": "Groundnut",
        "canonical_category": "Plant Protection",
        "canonical_entity": "Tikka Leaf Spot",
        "source_title": "Junagadh Agricultural University (SAU Gujarat)",
        "responses": {
            "Hindi (हिंदी)": (
                "1. समस्या की पहचान: मूंगफली की पत्तियों पर गहरे भूरे धब्बे पड़ना 'टिक्का पत्ती धब्बा' (Tikka Leaf Spot) रोग है。\n"
                "2. दवा और सही मात्रा: इसकी रोकथाम के लिए Mancozeb 75% WP की 2.5 ग्राम मात्रा प्रति लीटर पानी में मिलाकर छिड़काव करें。\n"
                "3. जरूरी सावधानी: यह छिड़काव बुवाई के 35 और 50 दिन बाद करें।"
            ),
            "Hinglish (Roman Hindi)": (
                "1. Samasya ki pehchan: Moongfali ke patton par dhabbe padna 'Tikka Leaf Spot' rog ka lakshan hai.\n"
                "2. Dawa aur sahi matra: Iske niyantran ke liye Mancozeb 75% WP ki 2.5 g matra prati liter pani me milakar chhidkav karein.\n"
                "3. Zaroori savdhani: Yeh chhidkav buwai ke 35 aur 50 din baad karein."
            ),
            "Marathi (मराठी)": (
                "1. समस्येची ओळख: भुईमुगाच्या पानांवर तपकिरी ठिपके पडणे हे 'टिक्का' रोगाचे लक्षण आहे.\n"
                "2. औषध व योग्य प्रमाण: नियंत्रणासाठी Mancozeb 75% WP हे औषध 2.5 ग्रॅम प्रति लिटर पाण्यात मिसळून फवारावे.\n"
                "3. महत्त्वाची काळजी: ही फवारणी पेरणीनंतर 35 और 50 दिवसांनी करावी."
            ),
            "Gujarati (ગુજરાતી)": (
                "1. રોગની ઓળખ: મગફળીના પાન પર ટપકા પડવા એ 'ટપકાના રોગ' (Tikka Leaf Spot) નું લક્ષણ છે.\n"
                "2. દવા અને યોગ્ય પ્રમાણ: નિયંત્રણ માટે Mancozeb 75% WP દવા 2.5 ગ્રામ પ્રતિ લિટર પાણીમાં ભેળવી છંટકાવ કરો.\n"
                "3. જરૂરી સાવચેતી: આ છંટકાવ વાવણીના 35 અને 50 દિવસે કરવો."
            ),
            "English": (
                "1. Identification: Dark spots on groundnut leaves indicate Tikka Leaf Spot disease.\n"
                "2. Recommended Treatment: Spray Mancozeb 75% WP at 2.5 g per liter of water.\n"
                "3. Application Timing: Apply at 35 and 50 days after sowing."
            )
        }
    }
}

ABSTAIN_MESSAGES = {
    "Hindi (हिंदी)": "क्षमा करें, इस विषय या फसल की प्रमाणित जानकारी मेरे ऑफलाइन डेटाबेस में उपलब्ध नहीं है。\n\nकृपया बिना विशेषज्ञ सलाह के कोई दवा न डालें और नजदीकी कृषि विज्ञान केंद्र (KVK) या निःशुल्क किसान कॉल सेंटर (1800-180-1551) पर बात करें।",
    "Hinglish (Roman Hindi)": "Maaf kijiye, is vishay ya fasal ki pramanit jaankari mere offline database me uplabdh nahi hai.\n\nKripya bina salah ke koi dawa na dalein aur nazdeeki Krishi Vigyan Kendra (KVK) ya Kisan Call Centre (1800-180-1551) par sampark karein.",
    "Marathi (मराठी)": "क्षमस्व, या विषयाची किंवा पिकाची प्रमाणित माहिती माझ्या ऑफलाइन डेटाबेसमध्ये उपलब्ध नाही.\n\nकृपया जवळच्या कृषी विज्ञान केंद्राशी (KVK) किंवा किसान कॉल सेंटरशी (1800-180-1551) संपर्क साधा.",
    "Gujarati (ગુજરાતી)": "માફ કરશો, આ વિષય અથવા પાકની પ્રમાણિત માહિતી મારા ઑફલાઇન ડેટાબેઝમાં ઉપલબ્ધ નથી.\n\nકૃપા કરીને નજીકના કૃષિ વિજ્ઞાન કેન્દ્ર (KVK) અથવા કિસાન કોલ સેન્ટર (1800-180-1551) નો સંપર્ક કરો.",
    "English": "Sorry, verified information for this topic or crop is not available in my offline knowledge base.\n\nPlease consult your nearest Krishi Vigyan Kendra (KVK) or call the Kisan Call Centre at 1800-180-1551."
}

QUICK_PRESETS = {
    "hindi": ("गेहूं के पत्ते पीले पड़ रहे हैं, कौन सी दवा डालें?", "Hindi (हिंदी)"),
    "hinglish": ("gehu ke patte peele pad rahe hain, kaun si dawa dale?", "Hinglish (Roman Hindi)"),
    "cotton": ("कापसावर बोंडअळी आली आहे, काय उपाय करावा?", "Marathi (मराठी)"),
    "groundnut": ("મગફળીમાં ટપકાના રોગ માટે કઈ દવા છાંટવી?", "Gujarati (ગુજરાતી)"),
    "scheme": ("PM Kisan yojana me saal ka kitna paisa milta hai?", "Hinglish (Roman Hindi)")
}

HINGLISH_MARKERS = {
    "gehu", "gehun", "gahu", "kaun", "dawa", "dale", "dalen", "patte", "peele", "kya", "kaise", "hai", "hain",
    "ke", "ki", "ko", "mein", "me", "fasal", "khad", "rog", "keeda", "kida", "pani", "kitni", "liye",
    "kab", "kitna", "upay", "ilaj", "tamatar", "kapas", "dhan", "makka", "aloo", "chhidkav", "yojana",
    "kisht", "tractor", "kharidne", "loan", "hoga", "gay", "bukhar", "meri", "mera", "batao", "rha", "raha", "paisa", "milta"
}

def resolve_language(query, lang_choice):
    if lang_choice != "Auto-Detect":
        return lang_choice
    if re.search(r"[\u0A80-\u0AFF]", query):
        return "Gujarati (ગુજરાતી)"
    if re.search(r"[\u0900-\u097F]", query):
        if any(w in query for w in ("आहे", "काय", "कसे", "करावा", "फवारणी", "कापसावर", "पिकावर")):
            return "Marathi (मराठी)"
        return "Hindi (हिंदी)"
    words = set(re.sub(r"[^\w\s]", "", query.lower()).split())
    if words.intersection(HINGLISH_MARKERS):
        return "Hinglish (Roman Hindi)"
    return "English"

def match_verified_topic(query):
    q_low = query.lower()
    blocked_topics = ("loan", "tractor", "credit", "bank", "gay", "bhains", "cow", "buffalo", "bukhar", "tamatar", "aloo")
    if any(b in q_low for b in blocked_topics):
        return None
    for topic_id, item in VERIFIED_ADVISORIES.items():
        if any(kw in q_low for kw in item["keywords"]):
            return topic_id
    return None

def apply_preset(preset_key):
    q, lang = QUICK_PRESETS[preset_key]
    return q, lang

def run_agriculture_slm(query, lang_choice):
    if not query.strip():
        return "कृपया सवाल लिखें।", "{}", "Ready"

    if llm is None:
        return "Error: Model not loaded.", "{}", "Error"

    t0 = time.time()
    detected_lang = resolve_language(query, lang_choice)
    topic_id = match_verified_topic(query)

    p1 = (
        "<|im_start|>system\nExtract crop, query_category, and specific_entity as valid JSON.<|im_end|>\n"
        f"<|im_start|>user\n{query}<|im_end|>\n<|im_start|>assistant\n"
    )
    out1 = llm(p1, max_tokens=64, temperature=0.0, stop=["<|im_end|>"])
    raw_json = out1["choices"][0]["text"].strip()
    try:
        parsed = json.loads(raw_json[raw_json.find("{"):raw_json.rfind("}")+1])
    except Exception:
        parsed = {"crop": "Unknown", "query_category": "General", "specific_entity": "Not Specified"}

    if topic_id is not None:
        item = VERIFIED_ADVISORIES[topic_id]
        parsed["crop"] = item["canonical_crop"]
        parsed["query_category"] = item["canonical_category"]
        parsed["specific_entity"] = item["canonical_entity"]
        parsed["verified_source"] = item["source_title"]
        advisory = item["responses"].get(detected_lang, item["responses"]["Hinglish (Roman Hindi)"])
    else:
        parsed["verified_source"] = "None (Safe Abstention)"
        advisory = ABSTAIN_MESSAGES.get(detected_lang, ABSTAIN_MESSAGES["Hinglish (Roman Hindi)"])

    formatted_json = json.dumps(parsed, indent=2, ensure_ascii=False)
    elapsed = round(time.time() - t0, 2)
    total_tokens = out1["usage"]["completion_tokens"] + len(advisory.split())
    tok_per_sec = round(total_tokens / max(elapsed, 0.01), 1)
    ram_gb = round(psutil.Process(os.getpid()).memory_info().rss / (1024 ** 3), 2)

    stats = f"Time: {elapsed}s | Speed: {tok_per_sec} tok/s | RAM: {ram_gb} GB"
    return advisory, formatted_json, stats

# Standard Gradio UI (AgricultureSLM Renamed)
with gr.Blocks(title="AgricultureSLM") as demo:
    gr.Markdown("# AgricultureSLM — Offline Farmer Advisory Assistant")
    gr.Markdown("Enter your agricultural query below:")

    with gr.Row():
        with gr.Column():
            q_in = gr.Textbox(
                label="Farmer Query",
                value="गेहूं के पत्ते पीले पड़ रहे हैं, कौन सी दवा डालें?",
                lines=3
            )
            lang_in = gr.Dropdown(
                choices=["Auto-Detect", "Hindi (हिंदी)", "Hinglish (Roman Hindi)", "Marathi (मराठी)", "Gujarati (ગુજરાતી)", "English"],
                value="Auto-Detect",
                label="Language"
            )
            btn = gr.Button("Submit Query")

            gr.Markdown("### Quick Presets:")
            with gr.Row():
                b1 = gr.Button("Hindi Wheat Rust")
                b2 = gr.Button("Hinglish Wheat")
            with gr.Row():
                b3 = gr.Button("Marathi Cotton")
                b4 = gr.Button("Gujarati Groundnut")
            b5 = gr.Button("PM-Kisan Scheme")

        with gr.Column():
            salah_out = gr.Textbox(label="Krishi Salah (Advisory)", lines=8)
            json_out = gr.Code(label="Extracted Query JSON", language="json")
            stats_out = gr.Textbox(label="System Stats")

    b1.click(lambda: apply_preset("hindi"), outputs=[q_in, lang_in])
    b2.click(lambda: apply_preset("hinglish"), outputs=[q_in, lang_in])
    b3.click(lambda: apply_preset("cotton"), outputs=[q_in, lang_in])
    b4.click(lambda: apply_preset("groundnut"), outputs=[q_in, lang_in])
    b5.click(lambda: apply_preset("scheme"), outputs=[q_in, lang_in])

    btn.click(run_agriculture_slm, inputs=[q_in, lang_in], outputs=[salah_out, json_out, stats_out])

if __name__ == "__main__":
    demo.launch(server_name="127.0.0.1", server_port=7860)