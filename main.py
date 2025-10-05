from flask import Flask, render_template, request, jsonify, session, send_file
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
import random, string, os, json
import numpy as np
import cv2
from datetime import datetime

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET", "super-secret-key")

# ----------------- Mock State/District/Court Data -----------------
STATE_DATA = {
    "Telangana": {
        "Warangal": ["Warangal District Court", "Warangal Family Court"],
        "Hyderabad": ["City Civil Court", "High Court of Telangana"]
    },
    "Andhra Pradesh": {
        "Chittoor": ["Chittoor District Court"]
    }
}

# ----------------- Captcha -----------------
def random_text(length=5):
    chars = string.ascii_uppercase + string.digits
    return ''.join(random.choices(chars, k=length))

def create_enhanced_captcha(text):
    width, height = 200, 70
    img = Image.new('RGB', (width, height), (240, 240, 255))
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("arial.ttf", 36)
    except:
        font = ImageFont.load_default()

    x, y = 10 + random.randint(-2,6), 10 + random.randint(-2,6)
    draw.text((x+1, y+1), text, font=font, fill=(100,100,120))
    draw.text((x, y), text, font=font, fill=(10,10,40))

    # Add lines and noise
    for _ in range(4):
        draw.line((random.randint(0,100), random.randint(0,70),
                   random.randint(100,200), random.randint(0,70)), fill=(120,120,160))
    buf = BytesIO()
    img.save(buf, format='PNG')
    buf.seek(0)
    arr = np.frombuffer(buf.getvalue(), dtype=np.uint8)
    cv_img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    cv_img = cv2.bilateralFilter(cv_img, d=9, sigmaColor=75, sigmaSpace=75)
    kernel = np.array([[0,-1,0],[-1,5,-1],[0,-1,0]])
    cv_img = cv2.filter2D(cv_img, -1, kernel)
    pil_img = Image.fromarray(cv2.cvtColor(cv_img, cv2.COLOR_BGR2RGB))
    pil_img = ImageEnhance.Contrast(pil_img).enhance(1.4)
    pil_img = ImageEnhance.Sharpness(pil_img).enhance(1.2)
    draw2 = ImageDraw.Draw(pil_img)
    for _ in range(60):
        draw2.point((random.randint(0,width-1), random.randint(0,height-1)), fill=(180,180,200))
    out = BytesIO()
    pil_img.save(out, format='PNG')
    out.seek(0)
    return out

# ----------------- Routes -----------------
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/get_states")
def get_states():
    return jsonify({"states": sorted(list(STATE_DATA.keys()))})

@app.route("/get_districts")
def get_districts():
    state = request.args.get("state")
    districts = list(STATE_DATA.get(state, {}).keys()) if state else []
    return jsonify({"districts": sorted(districts)})

@app.route("/get_courts")
def get_courts():
    state = request.args.get("state")
    district = request.args.get("district")
    courts = STATE_DATA.get(state, {}).get(district, []) if state and district else []
    return jsonify({"courts": sorted(courts)})

@app.route("/get_captcha")
def get_captcha():
    text = random_text(5)
    session['captcha_text'] = text
    img_bytes = create_enhanced_captcha(text)
    return send_file(img_bytes, mimetype='image/png')

@app.route("/query_case", methods=["POST"])
def query_case():
    state = request.form.get("state")
    district = request.form.get("district")
    court_complex = request.form.get("court_complex")
    case_type = request.form.get("case_type")
    case_number = request.form.get("case_number")
    filing_year = request.form.get("filing_year")
    entered_captcha = request.form.get("captcha")

    real = session.get('captcha_text', '').strip().upper()
    if not entered_captcha:
        return jsonify({"error": "Please enter the captcha shown."}), 400
    if entered_captcha.strip().upper() != real:
        return jsonify({"error": "Captcha incorrect. Please try again.", "captcha_wrong": True}), 400

    if not state or not district or not court_complex or not case_number:
        return jsonify({"error": "Please fill all required fields."}), 400

    # Mock case details
    case_info = {
        "Case Number": case_number,
        "Case Type": case_type,
        "Court Complex": court_complex,
        "District": district,
        "Filing Year": filing_year,
        "State": state,
        "Petitioner": "John Doe",
        "Respondent": "Jane Smith",
        "Status": "Pending"
    }
    acts = ["Section 420 IPC", "Section 120B IPC"]
    orders = [
        {"date": "2023-03-10", "description": "Order passed for notice to respondent."},
        {"date": "2023-05-15", "description": "First hearing conducted."}
    ]
    process_history = [
        {"date": "2023-03-10", "status": "Notice issued"},
        {"date": "2023-05-15", "status": "Hearing conducted"}
    ]

    # ------------------- Save case to scraper folder -------------------
    try:
        os.makedirs("scraper", exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{case_number}_{state}_{timestamp}.json"
        filepath = os.path.join("scraper", filename)
        case_data = {
            "case_info": case_info,
            "acts": acts,
            "orders": orders,
            "process_history": process_history
        }
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(case_data, f, indent=4, ensure_ascii=False)
    except Exception as e:
        print("Error saving case:", e)

    return jsonify({
        "message": "Case found successfully",
        "case_info": case_info,
        "acts": acts,
        "orders": orders,
        "process_history": process_history,
        "saved_file": filepath
    }), 200

# ----------------- Run App -----------------
if __name__ == "__main__":
    app.run(debug=True)
