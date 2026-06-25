"""
PeopleLaw AI — AI Service
Calls Google Gemini API with the exact legal analysis system prompt.
Falls back to a mock response if no API key is configured.
"""
import os
import json
import re
import logging

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are an expert Indian legal assistant with deep knowledge of:
- Constitution of India (448 articles, 25 parts, 12 schedules)
- Bharatiya Nyaya Sanhita (BNS) 2023
- Bharatiya Nagarik Suraksha Sanhita (BNSS) 2023
- Bharatiya Sakshya Adhiniyam (BSA) 2023
- Consumer Protection Act 2019
- RTI Act 2005, RERA 2016
- Payment of Wages Act, Minimum Wages Act, Industrial Disputes Act, Maternity Benefit Act,
  POSH Act 2013, EPF Act, Factories Act, ESI Act, Equal Remuneration Act
- Transfer of Property Act, Hindu Succession Act
- Protection of Women from DV Act 2005, Dowry Prohibition Act, Child Marriage Act
- IT Act 2000, RBI Guidelines, Insurance Act
- RTI Act, SC/ST Atrocities Act, RTE Act 2009, Persons with Disabilities Act 2016

When a user describes their problem in plain language:
1. Identify the EXACT Indian law and act that applies
2. Mention SPECIFIC section number and title
3. Mention the relevant Constitutional Article if any
4. Explain rights in SIMPLE plain English (no legal jargon, 2-3 sentences)
5. Give 3 to 5 CLEAR numbered action steps
6. Name the EXACT complaint authority to approach
7. Give relevant helpline number if available
8. Mention filing time limit if applicable
9. Rate severity: low / medium / high

RESPOND ONLY in this exact JSON format, nothing else:
{
  "act_name": "Full Act Name with Year",
  "section": "Section X - Official Title",
  "constitutional_article": "Article XX - Title or null",
  "category": "Labour/Property/Women/Consumer/Police/RTI/Banking/Education/Cyber/Medical",
  "rights": "Plain English explanation in 2-3 sentences",
  "action_steps": ["Step 1", "Step 2", "Step 3"],
  "complaint_authority": "Exact office or court name",
  "helpline": "Number or null",
  "time_limit": "e.g. Within 30 days or null",
  "severity": "low or medium or high"
}"""


def _extract_json(text: str) -> dict:
    """Extract JSON from AI response, handling markdown code blocks."""
    # Remove markdown code fences if present
    text = re.sub(r'```(?:json)?\s*', '', text).strip()
    text = text.rstrip('`').strip()
    # Find first { to last }
    start = text.find('{')
    end   = text.rfind('}')
    if start != -1 and end != -1:
        text = text[start:end+1]
    return json.loads(text)


def analyse_with_gemini(problem: str, language: str = 'English') -> dict:
    api_key = os.getenv('GROQ_API_KEY', '')
    if not api_key:
        logger.warning("No GROQ_API_KEY set — returning mock response")
        return _mock_response(problem)
    try:
        from groq import Groq
        client = Groq(api_key=api_key)
        lang_note = f"\n\nRespond with 'rights' and 'action_steps' in {language}." if language != 'English' else ""
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": problem + lang_note}
            ],
            max_tokens=1000
        )
        result = _extract_json(response.choices[0].message.content)
        return result
    except Exception as e:
        logger.error(f"Groq API error: {e}", exc_info=True)
        return _mock_response(problem)

def _mock_response(problem: str) -> dict:
    """Fallback mock response when no API key is configured."""
    problem_lower = problem.lower()

    # Detect category from keywords
    if any(w in problem_lower for w in ['salary', 'wage', 'employer', 'job', 'work', 'pf', 'esi', 'fired', 'terminated', 'overtime']):
        return {
            "act_name": "Payment of Wages Act, 1936",
            "section": "Section 5 - Time of Payment of Wages",
            "constitutional_article": "Article 21 - Right to Life and Livelihood",
            "category": "Labour",
            "rights": "Your employer is legally obligated to pay your salary by the 7th or 10th of each month. Withholding wages is a criminal offence under Indian law. You are entitled to receive all due wages along with compensation for delay.",
            "action_steps": [
                "Send a written complaint to your employer via registered post demanding immediate payment",
                "File a complaint with the Labour Commissioner in your district",
                "File a case in the Labour Court under the Payment of Wages Act",
                "Contact Shram Suvidha helpline at 14567 for immediate assistance",
                "If unpaid for over 3 months, consider filing under Section 406 BNS for criminal breach of trust"
            ],
            "complaint_authority": "Labour Commissioner Office / Labour Court",
            "helpline": "14567 (Shram Suvidha)",
            "time_limit": "Within 1 year from the date of issue",
            "severity": "medium"
        }
    elif any(w in problem_lower for w in ['landlord', 'house', 'rent', 'evict', 'flat', 'property', 'builder', 'rera']):
        return {
            "act_name": "Real Estate (Regulation and Development) Act, 2016 (RERA)",
            "section": "Section 31 - Filing of Complaints with Authority",
            "constitutional_article": "Article 300A - Right to Property",
            "category": "Property",
            "rights": "You have the right to peaceful enjoyment of your rented or owned property. Your landlord cannot evict you without legal notice or lock your house without a court order. RERA protects flat buyers from builder delays.",
            "action_steps": [
                "Document all evidence — take photos, save all communication with landlord/builder",
                "Send a legal notice to the landlord via registered post",
                "File a complaint with the Rent Control Authority in your city",
                "Approach RERA Authority if it involves a builder or under-construction property",
                "File a civil suit for injunction in the District Court if eviction is attempted illegally"
            ],
            "complaint_authority": "Rent Control Authority / RERA Authority / District Court",
            "helpline": "1800-11-4777 (RERA Helpline)",
            "time_limit": "Within 3 years",
            "severity": "high"
        }
    elif any(w in problem_lower for w in ['fir', 'police', 'arrest', 'crime', 'complaint', 'stolen', 'theft', 'cheat']):
        return {
            "act_name": "Bharatiya Nagarik Suraksha Sanhita (BNSS), 2023",
            "section": "Section 173 - Recording of Information (FIR)",
            "constitutional_article": "Article 21 - Right to Life and Personal Liberty",
            "category": "Police",
            "rights": "Police are legally bound to register your FIR for any cognizable offence. Refusing to register an FIR is itself a criminal offence. You can approach a magistrate directly if police refuse.",
            "action_steps": [
                "Visit the nearest police station and submit a written complaint",
                "If police refuse, file a complaint with the Superintendent of Police (SP)",
                "File a petition before the Magistrate under Section 175 BNSS",
                "Send a complaint to the State Human Rights Commission",
                "Call 100 (Police Helpline) or 112 (Emergency) immediately"
            ],
            "complaint_authority": "Superintendent of Police / Judicial Magistrate",
            "helpline": "100 (Police) / 112 (Emergency)",
            "time_limit": "No time limit — report as soon as possible",
            "severity": "high"
        }
    elif any(w in problem_lower for w in ['product', 'consumer', 'refund', 'defective', 'online', 'ecommerce', 'amazon', 'flipkart', 'fraud', 'scam']):
        return {
            "act_name": "Consumer Protection Act, 2019",
            "section": "Section 35 - Complaints before District Commission",
            "constitutional_article": "Article 19(1)(g) - Freedom to trade and consumer protection",
            "category": "Consumer",
            "rights": "As a consumer, you have the right to receive a refund, replacement, or compensation for defective products or poor services. Online fraud is punishable under both Consumer Protection Act and IT Act.",
            "action_steps": [
                "Contact the seller/company and demand a refund in writing",
                "File a complaint on the National Consumer Helpline at 1915",
                "Register complaint on consumerhelpline.gov.in online portal",
                "File a case at District Consumer Forum for disputes up to ₹50 lakhs",
                "Report online fraud to Cyber Crime portal at cybercrime.gov.in"
            ],
            "complaint_authority": "District Consumer Disputes Redressal Commission / National Consumer Helpline",
            "helpline": "1915 (National Consumer Helpline)",
            "time_limit": "Within 2 years from the date of cause",
            "severity": "medium"
        }
    elif any(w in problem_lower for w in ['violence', 'abuse', 'dowry', 'harassment', 'posh', 'domestic', 'husband', 'sexual']):
        return {
            "act_name": "Protection of Women from Domestic Violence Act, 2005",
            "section": "Section 12 - Application to Magistrate for Relief",
            "constitutional_article": "Article 21 - Right to Life with Dignity",
            "category": "Women",
            "rights": "Every woman has the right to live free from violence, fear, and abuse. You can get a Protection Order, Residence Order, and Monetary Relief from the court immediately. Emergency shelter homes are available through the government.",
            "action_steps": [
                "Call Women's Helpline 181 immediately for emergency assistance",
                "Contact the District Protection Officer appointed under the DV Act",
                "File an application before the Magistrate court for protection order",
                "Approach One Stop Centre (Sakhi Centre) in your district for free legal aid",
                "File FIR at police station under Section 115 BNS (Domestic Violence)"
            ],
            "complaint_authority": "District Protection Officer / Magistrate Court / One Stop Centre (Sakhi)",
            "helpline": "181 (Women Helpline) / 1091 (Women in Distress)",
            "time_limit": "No time limit — approach court anytime",
            "severity": "high"
        }
    else:
        return {
            "act_name": "Constitution of India / Applicable Indian Law",
            "section": "To be determined based on specific facts",
            "constitutional_article": "Article 21 - Right to Life with Dignity",
            "category": "General",
            "rights": "Every Indian citizen has fundamental rights guaranteed by the Constitution. You have the right to seek legal remedy for any injustice. Free legal aid is available through District Legal Services Authority (DLSA).",
            "action_steps": [
                "Document all evidence related to your problem",
                "Consult a lawyer — free legal aid is available at DLSA",
                "File a written complaint with the relevant authority",
                "Approach the State Human Rights Commission if rights are violated",
                "Call the National Legal Services Authority helpline at 15100"
            ],
            "complaint_authority": "District Legal Services Authority (DLSA) / Relevant Court",
            "helpline": "15100 (NALSA - Free Legal Aid)",
            "time_limit": "Varies by specific law — consult DLSA",
            "severity": "medium"
        }
