import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(PROJECT_ROOT)
if PARENT_DIR not in sys.path:
    sys.path.insert(0, PARENT_DIR)

from flask import Flask, request,jsonify
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from dotenv import load_dotenv
import uuid # generates unique IDS FOR EACH SUBMISSION
from datetime import datetime #Timestamps for audit logs
from scores.llmclassifier import classify_with_llm
from scores.stylometric import classify_with_stylometric
from utils.lables import generate_label_score
from utils.scoring import calculate_with_confidence
from utils.auditlogs import read_log, write_log



app = Flask(__name__)

# RATE_LIMITER_SETUP

limiter = Limiter(
    get_remote_address,
    app= app ,
    default_limits=[],
    storage_uri="memory://"
)

# AUDIT_LOG_SETUP
read_log()
write_log()

# ROUTES
#OUR API ENDPOINTS

@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Provenance Guard API is running",
        "endpoints": {
            "POST /submit": "Submit text for classification",
            "POST /appeal": "Submit an appeal for a prior classification",
            "GET /log": "View stored audit log entries"
        }
    }), 200

@app.route("/submit", methods=["POST"])
@limiter.limit("10 per minute;100 per day")

def submit():
    #Main endpoint
    DATA = request.get_json() #The json body sent by the user
    if not DATA or "Text" not in DATA or "Creator_ID" not in DATA:
        return jsonify({"error":"Please provide text and creator ID"}),400
    
    text = DATA["Text"]
    creator_id = DATA["Creator_ID"]
    # Generate unique ID for this submission
    content_id = str(uuid.uuid4())

     # Run both detection signals
    llm_score = classify_with_llm(text)
    style_score = classify_with_stylometric(text)
    # Calculate combined confidence score
    confidence = calculate_with_confidence(llm_score, style_score)
    
    # Generate transparency label
    label =generate_label_score(confidence)
    #  BUILD AUDIT LOG ENTRY    

    log_entry = {
        "content_id":content_id,
        "creator_id":creator_id,
        "timestamp":datetime.utcnow().isoformat()+ "Z",
        "attribution":label["Category"],
        "confidence":confidence,
        "llmScore":llm_score,
        "style_score":style_score,
        "status":"classified"

    }

    write_log(log_entry)
    #SAVING TO OUR LOG FILE

    # RESPONSE TO USER
    return jsonify({
        "content_id": content_id,
        "attribution": label["Category"],
        "confidence": confidence,
        "llm_score": llm_score,
        "style_score": style_score,
        "label": label["Text"],
        "status": "classified"
    }), 200
    # 200 means "success"


#APPEAL END POINT
@app.route("/appeal", methods =["POST"])

def appeal():
    #USER CAN CONTEST A CLASSIFICATION HERE
    #THEY CAN PROVDE THEIR CONTENT ID AND REASONING

    DATA = request.get_json()

    if not DATA or "content_id" not in DATA or "creator_reasoning" not in DATA:
        return jsonify({"error":"Please provide content_id and creator_reasoning"})
    
    content_id = DATA["content_id"]
    creator_reasoning = DATA["creator_reasoning"]

    # Find and update the original Log entry
    entries = read_log()
    found = False

    for entry in entries:
        if entry["content_id"] ==content_id:
            entry["status"] ="under_review"
            entry["appeal_reasoning"] = creator_reasoning
            #SAVE THE CREATORS EXPLANATION
            entry["appeal_timestamp"] = datetime.utcnow().isoformat() + "Z"
            found =True
            break
        
    if not found:
        return jsonify({"error":"Content ID not found"}), 404
    
    # SAVE UPDATED LOGS
    write_log(entries)

    return jsonify({
      "message":'APPEAL RECEIVED SUCCESSFULLY',
      "content_id":content_id,
      "status":"under_review"
    }),200

@app.route("/log", methods = ["GET"])
def get_logs():
    entries = read_log()
    return jsonify({
        "total_entries":len(entries),
        "entries": entries
    }),200

if __name__  =="__main__":
    app.run(debug=True)










