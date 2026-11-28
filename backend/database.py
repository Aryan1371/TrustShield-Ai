import json
import os
from datetime import datetime
from sqlalchemy import (
    create_engine, Column, Integer, String, Text, Boolean, DateTime, ForeignKey
)
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

_default_db = "sqlite:////tmp/trustshield.db" if os.getenv("VERCEL") else "sqlite:///./trustshield.db"
DATABASE_URL = os.getenv("DATABASE_URL", _default_db)

# SQLite connection args for multithreaded FastAPI handling
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    is_admin = Column(Boolean, default=False, nullable=False)
    token_version = Column(Integer, default=1, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    scans = relationship("ScanRecord", back_populates="user", cascade="all, delete-orphan")
    reports = relationship("CommunityReport", back_populates="user", cascade="all, delete-orphan")
    reset_tokens = relationship("PasswordResetToken", back_populates="user", cascade="all, delete-orphan")


class ScanRecord(Base):
    __tablename__ = "scan_records"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    scan_type = Column(String(50), nullable=False, index=True)  # message, url, screenshot, news
    submitted_content = Column(Text, nullable=False)
    risk_score = Column(Integer, nullable=False)  # 0 to 100
    risk_level = Column(String(20), nullable=False, index=True)  # low, medium, high
    analysis_result = Column(Text, nullable=False)  # JSON serialized result
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    user = relationship("User", back_populates="scans")


class CommunityReport(Base):
    __tablename__ = "community_reports"

    id = Column(Integer, primary_key=True, index=True)
    reference_id = Column(String(32), unique=True, index=True, nullable=False)  # TSA-REP-XXXXXXXX
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    category = Column(String(100), nullable=False, index=True)
    description = Column(Text, nullable=False)
    suspicious_url = Column(String(500), nullable=True)
    phone_number = Column(String(50), nullable=True)
    message = Column(Text, nullable=True)
    incident_date = Column(String(50), nullable=True)
    screenshot_filename = Column(String(255), nullable=True)
    status = Column(String(50), default="Submitted", nullable=False, index=True)  # Submitted, Under Review, Verified, Dismissed
    moderation_notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    user = relationship("User", back_populates="reports")


class ScamAlert(Base):
    __tablename__ = "scam_alerts"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False, index=True)
    category = Column(String(100), nullable=False, index=True)
    risk_level = Column(String(20), default="high", nullable=False)  # high, medium, low
    description = Column(Text, nullable=False)
    how_it_works = Column(Text, nullable=False)
    warning_signs = Column(Text, nullable=False)  # JSON array
    prevention_tips = Column(Text, nullable=False)  # JSON array
    source_name = Column(String(255), default="CERT-In", nullable=False)
    source_url = Column(String(500), nullable=True)
    is_published = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


class QuizQuestion(Base):
    __tablename__ = "quiz_questions"

    id = Column(Integer, primary_key=True, index=True)
    category = Column(String(100), nullable=False, index=True)
    difficulty = Column(String(50), nullable=False, index=True)  # Beginner, Intermediate, Advanced
    question = Column(Text, nullable=False)
    options = Column(Text, nullable=False)  # JSON array of options
    correct_answer = Column(Integer, nullable=False)  # Index of correct option (0-based)
    explanation = Column(Text, nullable=False)


class AdminAuditLog(Base):
    __tablename__ = "admin_audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=True, index=True)
    action = Column(String(100), nullable=False, index=True)
    target_type = Column(String(100), nullable=True)
    target_id = Column(String(100), nullable=True)
    details = Column(Text, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)


class PasswordResetToken(Base):
    __tablename__ = "password_reset_tokens"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    token_hash = Column(String(128), unique=True, index=True, nullable=False)
    expires_at = Column(DateTime, nullable=False)
    is_used = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    user = relationship("User", back_populates="reset_tokens")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def seed_initial_data(db):
    """Seed the 7 core verified scam advisories and quiz question bank if not already present."""
    # 1. Seed Scam Alerts
    existing_alerts_count = db.query(ScamAlert).count()
    if existing_alerts_count == 0:
        initial_alerts = [
            {
                "title": "Digital Arrest Extortion Scheme",
                "category": "Extortion / Impersonation",
                "risk_level": "high",
                "description": "Scammers impersonate law enforcement agencies (CBI, ED, Cyber Police, Customs) via Skype/WhatsApp video calls, falsely claiming your Aadhaar or phone is linked to money laundering, terror funding, or illegal parcels.",
                "how_it_works": "Victims receive a call alleging their credentials were found in intercepted narcotics or fake bank accounts. The fraudster dresses in police uniform against a fake backdrop, produces forged arrest warrants, and forces the victim to stay on continuous video call ('Digital Arrest') until they transfer funds to a 'government verification escrow' account.",
                "warning_signs": json.dumps([
                    "Video calls claiming to be from Supreme Court, CBI, Mumbai Police, or Telecom department",
                    "Demands to stay on continuous video call without talking to family or lawyer",
                    "Threats of immediate imprisonment or seizure of bank accounts",
                    "Request to transfer money to a 'clearing account' or 'reserve RBI account'"
                ]),
                "prevention_tips": json.dumps([
                    "Remember: Indian law enforcement NEVER arrests anyone via Skype or video calls",
                    "No legal provision for 'Digital Arrest' exists in Indian criminal jurisprudence",
                    "Immediately disconnect and dial National Cyber Crime Helpline 1930",
                    "File an official complaint at cybercrime.gov.in"
                ]),
                "source_name": "Ministry of Home Affairs & CERT-In",
                "source_url": "https://cybercrime.gov.in"
            },
            {
                "title": "UPI QR Code Reverse Payment Scam",
                "category": "UPI & Payment Fraud",
                "risk_level": "high",
                "description": "Fraudsters targeting online sellers (OLX, Quikr, Facebook Marketplace) claim they are paying for goods via UPI by sending a QR code, tricking the seller into debiting their own account.",
                "how_it_works": "The scammer pretends to be an interested buyer, agrees to buy the item without bargaining, and sends a QR code or payment request link. They tell the seller: 'Scan this QR code and enter your UPI PIN to receive the money.' In reality, scanning a QR code and entering a PIN always DEBITS money from your account.",
                "warning_signs": json.dumps([
                    "Buyer asks you to scan a QR code to RECEIVE money",
                    "Any request asking you to enter your UPI PIN to accept a payment",
                    "Over-eager buyers who refuse in-person inspection or cash on delivery",
                    "Collect-request notifications on PhonePe/GooglePay/Paytm claiming to credit money"
                ]),
                "prevention_tips": json.dumps([
                    "Golden Rule: You NEVER need to scan a QR code or enter your UPI PIN to RECEIVE money",
                    "UPI PIN is required ONLY to authorize payments OUT of your bank account",
                    "Decline any 'collect request' received from unknown buyers",
                    "Report the fraudster's VPA/UPI ID directly inside your payment app and to 1930"
                ]),
                "source_name": "NPCI & CyberDost",
                "source_url": "https://www.npci.org.in"
            },
            {
                "title": "Electricity Bill Disconnection SMS Scam",
                "category": "SMS Phishing (Smishing)",
                "risk_level": "high",
                "description": "Mass SMS or WhatsApp messages claiming your power or electricity will be disconnected tonight due to an unpaid previous month bill, providing an urgent helpline number.",
                "how_it_works": "Messages read: 'Dear Consumer, Your electricity power will be disconnected tonight at 9:30 PM from the power office because your previous bill was not updated. Please immediately contact electricity officer Mr. Sharma on 98XXXXXXXX.' When victims call, they are instructed to install remote desktop apps (AnyDesk, TeamViewer) or pay Rs 10 via a malicious link that drains their bank account.",
                "warning_signs": json.dumps([
                    "SMS sent from personal 10-digit mobile numbers (+91...) instead of registered company sender headers (e.g., AD-MSEB, VM-BESCOM)",
                    "Severe time pressure claiming power will be cut tonight",
                    "Instructions to install AnyDesk, QuickSupport, or download an external APK file",
                    "Requests to make a nominal test transaction (e.g. Rs 10) on an unknown portal"
                ]),
                "prevention_tips": json.dumps([
                    "Electricity distribution boards (DISCOMs) never send disconnection threats from personal mobile numbers",
                    "Verify your bill status exclusively on the official DISCOM website or mobile app",
                    "Never install any remote access tool (AnyDesk, RustDesk, QuickSupport) on recommendation of an unknown caller",
                    "Block and report the sender's number on WhatsApp and Chakshu portal"
                ]),
                "source_name": "State Electricity Boards & CERT-In",
                "source_url": "https://www.cert-in.org.in"
            },
            {
                "title": "Fake Malicious APKs Disguised as Government Schemes",
                "category": "Malware & Trojans",
                "risk_level": "high",
                "description": "Circulation of weaponized Android APK files via WhatsApp or SMS, disguised as PM-Kisan Yojana, YONO SBI rewards, or courier delivery address confirmation.",
                "how_it_works": "Victims receive a message encouraging them to download an APK file (e.g., `SBI_Rewards.apk`, `PM_Kisan_Kist.apk`, `IndiaPost_Track.apk`). Upon installation, the malware requests sensitive permissions (Accessibility Service, SMS read/receive, Call overlay). It silently forwards incoming OTPs to fraudsters and accesses netbanking credentials.",
                "warning_signs": json.dumps([
                    "File links ending with `.apk` sent through WhatsApp, Telegram, or SMS",
                    "Prompts urging you to enable 'Install from Unknown Sources' in Android settings",
                    "Apps requesting SMS reading, Accessibility, or Notification access immediately upon install",
                    "Offers of free government money, lottery schemes, or cashback requiring an app install"
                ]),
                "prevention_tips": json.dumps([
                    "Never download or install `.apk` files received over social media or messaging platforms",
                    "Download applications strictly from the Google Play Store or Apple App Store",
                    "Keep 'Install from Unknown Sources' permanently disabled on your Android device",
                    "If installed accidentally, put phone in Airplane mode immediately, back up photos, and factory reset"
                ]),
                "source_name": "CERT-In Cyber Security Advisory",
                "source_url": "https://www.cisa.gov"
            },
            {
                "title": "Part-Time Work-From-Home / YouTube Like Ponzi Scam",
                "category": "Investment / Task Scam",
                "risk_level": "high",
                "description": "Job offers promising Rs 3,000–10,000 daily for easy online tasks like liking YouTube videos, rating Google Maps hotels, or reviewing products on Telegram.",
                "how_it_works": "Victims are recruited via WhatsApp/Telegram and given 3 simple tasks (e.g., screenshot liking a video). They receive an initial small payout (Rs 150-500) to build trust. Then, they are added to VIP Telegram groups and coerced into 'prepaid crypto trading tasks' or 'deposit recharge tasks'. The money deposited is shown in a manipulated dashboard but can never be withdrawn without paying additional 'processing fees'.",
                "warning_signs": json.dumps([
                    "Unsolicited job offers on WhatsApp/Telegram with unrealistically high pay for basic tasks",
                    "Initial small payout followed by demands to deposit money to unlock higher commissions",
                    "Communication routed strictly through Telegram channels with anonymous admins",
                    "Fake crypto exchange portals or simulated balance dashboards showing inflated profits"
                ]),
                "prevention_tips": json.dumps([
                    "Legitimate companies never ask employees to pay or deposit money to work",
                    "Do not fall for small initial payments used as psychological bait",
                    "Never invest in unregulated cryptocurrency portals or Telegram groups",
                    "Report suspicious job recruiters to the National Cyber Crime Portal (1930)"
                ]),
                "source_name": "Ministry of Corporate Affairs & CyberDost",
                "source_url": "https://cybercrime.gov.in"
            },
            {
                "title": "Fake Customer Care Search Manipulation Fraud",
                "category": "Search Engine Poisoning",
                "risk_level": "medium",
                "description": "Fraudsters create fake Google Maps business listings or SEO-poisoned search results for airline, bank, courier, and e-commerce customer care numbers.",
                "how_it_works": "When a user searches Google for 'Zomato refund customer care' or 'SBI branch toll free number', they call a number posted by fraudsters on fake listings. The caller pretends to be support staff, sends a malicious payment link, or asks the caller to share their debit card details or UPI PIN to process a 'refund'.",
                "warning_signs": json.dumps([
                    "Customer service phone numbers starting with standard personal mobile digits (+91 7/8/9...)",
                    "Executive asks you to share your full debit card number, CVV, or UPI PIN for a refund",
                    "Executive sends you an SMS link to download remote screen sharing software",
                    "Refund process that requires you to pay money first or authorize a UPI request"
                ]),
                "prevention_tips": json.dumps([
                    "Always look up contact numbers inside the official mobile application or verified website only",
                    "Never trust phone numbers found directly on Google search snippet descriptions or Maps reviews",
                    "Real customer care never requires your ATM PIN, OTP, or CVV to process a refund",
                    "Legitimate refunds are credited back to your original source account automatically"
                ]),
                "source_name": "Reserve Bank of India (RBI Kehta Hai)",
                "source_url": "https://rbikehtahai.rbi.org.in"
            },
            {
                "title": "Pig Butchering (Sha Zhu Pan) & Crypto Romance Scam",
                "category": "Romance & Financial Fraud",
                "risk_level": "high",
                "description": "Sophisticated long-term confidence fraud where scammers cultivate romantic or personal relationships over weeks before steering victims into fraudulent investment platforms.",
                "how_it_works": "The scammer initiates contact via a 'wrong number' WhatsApp message, dating app (Tinder, Bumble), or LinkedIn. Over weeks, they build emotional intimacy. They boast of massive wealth made through cryptocurrency arbitrage or gold trading and offer to teach the victim. The victim deposits money into a rigged trading app; after accumulating substantial funds, withdrawals are frozen demanding 30% 'tax' or 'VIP clearance fee'.",
                "warning_signs": json.dumps([
                    "An attractive stranger initiates contact via a 'wrong number' message or dating app and quickly switches to WhatsApp",
                    "They avoid video calls or in-person meetings with various excuses (traveling, bad network)",
                    "Excessive focus on wealth, high-yield trading, or secret insider financial knowledge",
                    "Directing you to deposit funds into specific unverified crypto platforms or third-party bank accounts"
                ]),
                "prevention_tips": json.dumps([
                    "Never invest money on the recommendation of someone you have only met online",
                    "Use reverse image search on profile photos of online acquaintances to spot stolen model photos",
                    "Stick strictly to registered, SEBI/FIU-compliant financial institutions",
                    "If you cannot withdraw funds without paying an extra fee, it is 100% a scam—do not send more money"
                ]),
                "source_name": "Interpol & CERT-In Global Advisory",
                "source_url": "https://www.interpol.int"
            }
        ]
        for alert_data in initial_alerts:
            alert = ScamAlert(**alert_data)
            db.add(alert)
        db.commit()

    # 2. Seed Quiz Questions
    existing_quiz_count = db.query(QuizQuestion).count()
    if existing_quiz_count == 0:
        initial_questions = [
            {
                "category": "UPI & Payment Fraud",
                "difficulty": "Beginner",
                "question": "A buyer on OLX sends you a QR code and says: 'Scan this QR code and enter your UPI PIN to receive Rs 5,000 for your old sofa.' What will happen if you enter your UPI PIN?",
                "options": json.dumps([
                    "Rs 5,000 will be instantly credited to your bank account",
                    "Rs 5,000 will be debited (deducted) from your bank account",
                    "The transaction will be put on hold by the bank for 24 hours",
                    "Nothing, because UPI PIN is only for identification"
                ]),
                "correct_answer": 1,
                "explanation": "You NEVER enter your UPI PIN to receive money! Entering your UPI PIN is exclusively used to authorize deductions (debits) from your bank account. Scammers use fake QR codes to steal money."
            },
            {
                "category": "Extortion & Impersonation",
                "difficulty": "Beginner",
                "question": "You receive a video call on Skype from a person wearing a police uniform, claiming you are under 'Digital Arrest' for an illegal courier parcel sent to Cambodia. What should you do?",
                "options": json.dumps([
                    "Stay on the call and immediately transfer money to their 'escrow clearance' account",
                    "Share your bank statement and Aadhaar card to prove your innocence",
                    "Disconnect the call immediately; report it to Cyber Police helpline 1930, because 'Digital Arrest' does not legally exist",
                    "Borrow money from friends to pay the security bail bond requested on video call"
                ]),
                "correct_answer": 2,
                "explanation": "There is NO legal concept of 'Digital Arrest' in India. Law enforcement agencies (CBI, ED, Police, Customs) never interrogate suspects or demand money via Skype/WhatsApp video calls. Disconnect and dial 1930."
            },
            {
                "category": "SMS Phishing (Smishing)",
                "difficulty": "Intermediate",
                "question": "You get an SMS: 'Dear Customer, Your electricity will be disconnected tonight at 9:30 PM due to unpaid bill. Call officer at 9876543210 immediately.' What is the primary indicator of fraud here?",
                "options": json.dumps([
                    "The message came after 5 PM",
                    "It came from a standard 10-digit personal mobile number rather than a verified company header (e.g., VK-TNEB or AD-BESCOM)",
                    "It mentions 9:30 PM instead of midnight",
                    "It asked to pay the bill"
                ]),
                "correct_answer": 1,
                "explanation": "Official utility companies use verified corporate SMS sender IDs (such as AD-MSEB, VK-DHBVN). Government electricity boards never send disconnection threats from personal 10-digit mobile numbers with private phone contacts."
            },
            {
                "category": "Malware & Trojans",
                "difficulty": "Intermediate",
                "question": "A WhatsApp contact sends a file named 'PM_Kisan_16th_Kist_List.apk' and asks you to open it to check if your subsidy was credited. What risk does this pose?",
                "options": json.dumps([
                    "It will only open a PDF document safely",
                    "It is an Android Application Package (APK) that can install spyware to read your banking OTPs and steal account funds",
                    "It will clean junk files and speed up your phone",
                    "It is safe as long as your phone has an active antivirus"
                ]),
                "correct_answer": 1,
                "explanation": "APK files sent over WhatsApp or Telegram are dangerous. Once installed, trojans intercept your SMS messages, steal banking OTPs, and gain full control over your smartphone."
            },
            {
                "category": "Job & Investment Scams",
                "difficulty": "Beginner",
                "question": "A recruiter on Telegram offers you Rs 500 for liking 3 YouTube videos, and pays you immediately. Then they ask you to deposit Rs 2,000 to unlock a 'VIP Task' paying Rs 6,000. What is this scam?",
                "options": json.dumps([
                    "A legitimate gig-economy digital marketing program",
                    "A Task-based Ponzi scam: the initial small payout is psychological bait to steal your larger deposit",
                    "A government skill development employment scheme",
                    "A lottery reward sponsored by YouTube"
                ]),
                "correct_answer": 1,
                "explanation": "Scammers give small initial payouts (Rs 150-500) to win trust. Once you deposit larger sums for 'prepaid tasks', they freeze your money and invent fake withdrawal fees."
            },
            {
                "category": "URL & Phishing",
                "difficulty": "Advanced",
                "question": "Which of the following URLs is most likely a malicious phishing website spoofing the State Bank of India?",
                "options": json.dumps([
                    "https://www.onlinesbi.sbi/portal/index.html",
                    "https://retail.onlinesbi.pbi.gov.in",
                    "https://onlinesbi-kyc-verification.serveo.net/login.php",
                    "https://sbi.co.in/web/personal-banking"
                ]),
                "correct_answer": 2,
                "explanation": "The URL 'onlinesbi-kyc-verification.serveo.net' uses a tunneling/dynamic subdomain service ('serveo.net') with deceptive keywords ('onlinesbi-kyc-verification') in the subdomain to trick users into giving away netbanking credentials."
            },
            {
                "category": "Social Engineering",
                "difficulty": "Intermediate",
                "question": "A caller claims to be an SBI bank manager and says your debit card is blocked. They ask for your 16-digit card number, Expiry, CVV, and the OTP sent to your phone. What should you do?",
                "options": json.dumps([
                    "Share only the OTP but not the CVV",
                    "Share only the CVV because they are the bank manager",
                    "Never share CVV or OTP; no genuine bank employee will ever ask for confidential credentials",
                    "Ask them to deduct Rs 100 first to verify their identity"
                ]),
                "correct_answer": 2,
                "explanation": "Bank guidelines strictly mandate that bank officials will NEVER ask for your password, PIN, CVV, or OTP under any circumstance. Anyone asking for these is a fraudster."
            },
            {
                "category": "Search Engine Poisoning",
                "difficulty": "Advanced",
                "question": "You ordered food on an app and got the wrong order. You search Google for 'Zomato refund contact number' and call the first number listed. The person asks you to install AnyDesk. What happened?",
                "options": json.dumps([
                    "AnyDesk is required to show the spoiled food to the support team",
                    "Fraudsters poisoned Google search results with fake listings to gain remote control over your phone and drain your bank account",
                    "The company uses AnyDesk to process digital refund vouchers",
                    "It is safe if you uninstall AnyDesk after 5 minutes"
                ]),
                "correct_answer": 1,
                "explanation": "Scammers manipulate Google business listings and ads with fake toll-free numbers. Never install screen-sharing tools like AnyDesk or TeamViewer on an unknown person's advice."
            }
        ]
        for q_data in initial_questions:
            q = QuizQuestion(**q_data)
            db.add(q)
        db.commit()


def init_db():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_initial_data(db)
    finally:
        db.close()

