"""
GriefSync — FastAPI REST Backend API Server
===========================================
Serves APIs for React frontend UI:
- Agents listing & prompts
- Groq AI Chat & Tool Execution Loop
- Pre-filled PDF generation (Bank, Insurance, Documents, Checklists, Grief Resource)
- SQLite Session Persistence (Save / Load Family ID)
- Static React App hosting
"""

import os
import re
import json
import base64
from fastapi import FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from dotenv import load_dotenv
from groq import Groq

from agents import AGENTS, agent_keys, get_agent
from agent_runtime import AgentRuntime
from tools import (
    generate_bank_claim_pdf,
    generate_insurance_claim_pdf,
    generate_document_intimation_pdf,
    generate_grief_support_pdf,
    generate_checklist_pdf,
    validate_bank_form_inputs,
    TOOLS_SCHEMA,
    execute_tool_call,
)
from database import save_session, load_session, generate_session_code

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
MODEL = "llama-3.1-8b-instant"

app = FastAPI(title="GriefSync API", version="2.0.0")

# Enable CORS for local React development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Pydantic Schemas
class ChatRequest(BaseModel):
    agent_key: str
    history: list[dict]
    family_memory: dict
    language: str = "English"


class SaveSessionRequest(BaseModel):
    session_code: str
    family_memory: dict
    progress: dict
    active_agent: str = "document_guide"
    language: str = "English"
    messages: dict | None = None


class LoadSessionRequest(BaseModel):
    session_code: str


class BankPDFRequest(BaseModel):
    bank_name: str
    branch_name: str
    deceased_name: str
    account_number: str
    claimant_name: str
    date_of_demise: str


class DocumentPDFRequest(BaseModel):
    office_name: str
    document_name: str
    applicant_name: str
    deceased_name: str
    date_of_demise: str


class InsurancePDFRequest(BaseModel):
    company_name: str
    policy_number: str
    nominee_name: str
    deceased_name: str
    date_of_demise: str


class GriefPDFRequest(BaseModel):
    contact_person: str


class ChecklistPDFRequest(BaseModel):
    progress: dict


@app.get("/api/agents")
def get_agents():
    """Return clean list of all 6 agents (with SVG icon markers instead of emojis)."""
    result = []
    icon_map = {
        "doc_intell": "FileText",
        "document_guide": "FileText",
        "bank_guide": "Building2",
        "insurance_guide": "ShieldCheck",
        "scheme_guide": "Landmark",
        "funeral_guide": "HeartHandshake",
        "grief_support": "Heart",
    }
    for key in agent_keys():
        agent = get_agent(key)
        result.append({
            "key": key,
            "label": agent["label"],
            "icon": icon_map.get(key, "FileText"),
            "welcome": agent["welcome"],
            "quick_questions": agent["quick_questions"],
        })
    return {"status": "success", "agents": result}


def _clean_response_text(text: str) -> str:
    """Sanitize AI response to strip raw function call tags if emitted in text."""
    if not text:
        return ""
    cleaned = re.sub(r'<function=[^>]+>.*?</function>', '', text, flags=re.DOTALL)
    cleaned = re.sub(r'</?function[^>]*>', '', cleaned)
    cleaned = re.sub(r'\n{3,}', '\n\n', cleaned).strip()
    return cleaned


@app.post("/api/chat")
def chat_endpoint(req: ChatRequest):
    """Execute Autonomous Agent Runtime Engine."""
    user_message = req.history[-1]["content"] if req.history else ""
    history_before = req.history[:-1] if req.history else []

    try:
        runtime_result = AgentRuntime.process_turn(
            agent_key=req.agent_key,
            user_message=user_message,
            history=history_before,
            family_memory=req.family_memory,
            language=req.language
        )
        return runtime_result
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/api/session/save")
def api_save_session(req: SaveSessionRequest):
    """Save family session into SQLite database."""
    code = save_session(
        req.session_code,
        req.family_memory,
        req.progress,
        req.active_agent,
        req.language,
        req.messages
    )
    return {"status": "success", "session_code": code}


@app.post("/api/session/load")
def api_load_session(req: LoadSessionRequest):
    """Load family session by FAM-XXXX Family ID."""
    data = load_session(req.session_code)
    if not data:
        raise HTTPException(status_code=404, detail="Invalid Family ID")
    return {"status": "success", "data": data}


@app.post("/api/tools/pdf/bank")
def api_pdf_bank(req: BankPDFRequest):
    """Generate Bank Intimation Letter PDF."""
    errs = validate_bank_form_inputs(
        req.bank_name, req.branch_name, req.deceased_name,
        req.account_number, req.claimant_name, req.date_of_demise
    )
    if errs:
        raise HTTPException(status_code=400, detail=" | ".join(errs))

    pdf_bytes = generate_bank_claim_pdf(
        req.bank_name.strip(), req.deceased_name.strip(),
        req.claimant_name.strip(), req.account_number.strip(),
        req.date_of_demise.strip(), req.branch_name.strip()
    )
    b64_pdf = base64.b64encode(pdf_bytes).decode("utf-8")
    return {"status": "success", "filename": f"Bank_Claim_{req.bank_name.strip()}.pdf", "pdf_b64": b64_pdf}


@app.post("/api/tools/pdf/document")
def api_pdf_document(req: DocumentPDFRequest):
    """Generate Document Request Letter PDF."""
    pdf_bytes = generate_document_intimation_pdf(
        req.office_name.strip(), req.document_name.strip(),
        req.deceased_name.strip(), req.applicant_name.strip(),
        req.date_of_demise.strip()
    )
    b64_pdf = base64.b64encode(pdf_bytes).decode("utf-8")
    return {"status": "success", "filename": f"Document_Request_{req.document_name.strip()}.pdf", "pdf_b64": b64_pdf}


@app.post("/api/tools/pdf/insurance")
def api_pdf_insurance(req: InsurancePDFRequest):
    """Generate Insurance Death Claim PDF."""
    pdf_bytes = generate_insurance_claim_pdf(
        req.company_name.strip(), req.policy_number.strip(),
        req.deceased_name.strip(), req.nominee_name.strip(),
        req.date_of_demise.strip()
    )
    b64_pdf = base64.b64encode(pdf_bytes).decode("utf-8")
    return {"status": "success", "filename": f"Insurance_Claim_{req.policy_number.strip()}.pdf", "pdf_b64": b64_pdf}


@app.post("/api/tools/pdf/grief")
def api_pdf_grief(req: GriefPDFRequest):
    """Generate Grief Support Helpline Card PDF."""
    pdf_bytes = generate_grief_support_pdf(req.contact_person.strip() or "Family Member")
    b64_pdf = base64.b64encode(pdf_bytes).decode("utf-8")
    return {"status": "success", "filename": "Grief_Support_Card.pdf", "pdf_b64": b64_pdf}


@app.post("/api/tools/pdf/checklist")
def api_pdf_checklist(req: ChecklistPDFRequest):
    """Generate Progress Checklist PDF."""
    pdf_bytes = generate_checklist_pdf(req.progress)
    b64_pdf = base64.b64encode(pdf_bytes).decode("utf-8")
    return {"status": "success", "filename": "GriefSync_Checklist.pdf", "pdf_b64": b64_pdf}


# Static Frontend Hosting (when frontend dist exists)
DIST_PATH = os.path.join(os.path.dirname(__file__), "frontend", "dist")
if os.path.exists(DIST_PATH):
    app.mount("/assets", StaticFiles(directory=os.path.join(DIST_PATH, "assets")), name="assets")

    @app.get("/{full_path:path}")
    def serve_frontend(full_path: str):
        file_path = os.path.join(DIST_PATH, full_path)
        if os.path.exists(file_path) and os.path.isfile(file_path):
            return FileResponse(file_path)
        return FileResponse(os.path.join(DIST_PATH, "index.html"))
