
from flask import Flask, request, jsonify
from flask_cors import CORS
import pytesseract
from PIL import Image
import io
import re

app = Flask(__name__)
CORS(app)

@app.route("/extract", methods=["POST"])
def extract():
    # Check if file is in the request
    if "file" not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    try:
        # Read the image file
        img = Image.open(io.BytesIO(file.read()))

        # Extract text using Tesseract OCR
        extracted_text = pytesseract.image_to_string(img)

        # Basic parsing heuristics to produce structured output similar to parse_ocr.py
        raw = extracted_text
        lines = [l.strip() for l in raw.splitlines() if l.strip()]

        def find_after(labels, max_lines=2):
            lw = [l.lower() for l in lines]
            for i, l in enumerate(lw):
                for lab in labels:
                    if lab in l:
                        # return next non-empty lines joined
                        found = []
                        j = i + 1
                        while j < len(lines) and len(found) < max_lines:
                            if lines[j]:
                                found.append(lines[j])
                            j += 1
                        return " ".join(found) if found else None
            return None

        def normalize_email(s):
            if not s: return None
            s = s.replace(' ', '').replace(' .', '.').replace('[at]', '@').replace('(at)', '@')
            s = s.strip()
            m = re.search(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}', s)
            return m.group(0) if m else s

        def extract_phone(s):
            if not s: return None
            only = re.sub(r'[^0-9+]', '', s)
            digits = re.sub(r'[^0-9]', '', only)
            if len(digits) >= 10:
                p10 = digits[-10:]
                return f"+1-{p10[0:3]}-{p10[3:6]}-{p10[6:]}"
            if digits:
                return digits
            return only or None

        first = find_after(['first name', 'first narne', 'first'])
        last = find_after(['last name', 'last'])
        email = None
        # find any line with @
        for l in lines:
            if '@' in l:
                email = normalize_email(l)
                break
        if not email:
            email = find_after(['email address', 'email'])
            email = normalize_email(email)

        phone_raw = find_after(['phone number', 'phone'])
        phone = extract_phone(phone_raw)

        insurance = find_after(['insurance plan name', 'insurance plan', 'insurance'])
        clinician = find_after(['clinican name', 'clinician name', 'clinican'])
        clinician_npi = find_after(['npi'])

        # consent paragraph capture
        consent = None
        m = re.search(r'(By providing[\s\S]{0,400})', raw, re.IGNORECASE)
        if not m:
            m = re.search(r'(By envoling[\s\S]{0,400})', raw, re.IGNORECASE)
        if m:
            consent = m.group(1).strip()

        # zip code heuristic
        zip_match = re.search(r'\b(\d{5})(?:-\d{4})?\b', raw)
        zip_code = zip_match.group(1) if zip_match else None

        address_candidates = []
        for l in lines:
            if any(ch.isdigit() for ch in l) and any(c.isalpha() for c in l):
                address_candidates.append(l)
            elif ',' in l and any(word.isupper() for word in l.split()):
                address_candidates.append(l)
        address = ' | '.join(address_candidates[:3]) if address_candidates else None

        structured = {
            "source_filename": file.filename,
            "raw": raw,
            "patient": {
                "first_name": first,
                "last_name": last,
                "email": email,
                "phone": phone,
                "address": address,
                "zip_code": zip_code,
            },
            "insurance": {"name": insurance},
            "clinician": {"name": clinician, "npi": clinician_npi},
            "consent_text": consent
        }

        return jsonify(structured)
    except Exception as e:
        return jsonify({"error": f"Error processing image: {str(e)}"}), 500

if __name__ == "__main__":
    app.run(port=5000, debug=True)
