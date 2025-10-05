from flask import Flask, request, jsonify, send_file
import requests
from bs4 import BeautifulSoup

app = Flask(__name__)

# Example dataset or API to get state → district → court complexes
STATE_DATA = {
    "State1": {
        "DistrictA": ["Court1", "Court2"],
        "DistrictB": ["Court3"]
    },
    # ...
}

@app.route("/get_districts")
def get_districts():
    state = request.args.get("state")
    districts = list(STATE_DATA.get(state, {}).keys())
    return jsonify({"districts": districts})

@app.route("/get_courts")
def get_courts():
    state = request.args.get("state")
    district = request.args.get("district")
    courts = STATE_DATA.get(state, {}).get(district, [])
    return jsonify({"courts": courts})

@app.route("/get_captcha")
def get_captcha():
    # If the external court system has captcha, fetch the captcha image
    # Return image (or base64) to frontend
    # For example:
    captcha_resp = requests.get("https://courtportal.gov/get_captcha_image", stream=True)
    return send_file(captcha_resp.raw, mimetype="image/jpeg")

@app.route("/query_case", methods=["POST"])
def query_case():
    state = request.form.get("state")
    district = request.form.get("district")
    court_complex = request.form.get("court_complex")
    case_type = request.form.get("case_type")
    case_number = request.form.get("case_number")
    filing_year = request.form.get("filing_year")
    captcha = request.form.get("captcha")

    # Build payload / parameters expected by court API
    payload = {
        "state": state,
        "district": district,
        "courtComplex": court_complex,
        "caseType": case_type,
        "caseNo": case_number,
        "year": filing_year,
        "captcha": captcha
    }

    # Example endpoint (you need the actual one)
    url = "https://courtsystem.gov.in/case_status"
    resp = requests.post(url, data=payload)
    if resp.status_code != 200:
        return jsonify({"error": "Failed to fetch from court system."})

    # Parse response (HTML or JSON)
    data = {}
    soup = BeautifulSoup(resp.text, "html.parser")
    # Example parsing — depends on page structure
    data["party1"] = soup.select_one("#party1").text.strip()
    data["party2"] = soup.select_one("#party2").text.strip()
    data["next_hearing"] = soup.select_one("#nextHearing").text.strip()
    # etc...

    return jsonify({"data": data})
