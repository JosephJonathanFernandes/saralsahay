"""SQLite setup and seed data for SaralSahay.

Only well-known central schemes with official portals are seeded as
verified=1. Goa schemes (marked verified=0) are included as unverified
samples - check goa.gov.in before relying on their details.
"""
import sqlite3
import os
from datetime import date

DB_PATH = os.path.join(os.path.dirname(__file__), "instance", "schemes.db")
TODAY = date.today().isoformat()

SCHEMA = """
CREATE TABLE IF NOT EXISTS schemes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    department TEXT NOT NULL DEFAULT '',
    description TEXT NOT NULL DEFAULT '',
    simple_description TEXT NOT NULL DEFAULT '',
    eligibility TEXT NOT NULL DEFAULT '',
    benefits TEXT NOT NULL DEFAULT '',
    documents TEXT NOT NULL DEFAULT '',
    how_to_apply TEXT NOT NULL DEFAULT '',
    apply_url TEXT NOT NULL DEFAULT '',
    source_url TEXT NOT NULL DEFAULT '',
    level TEXT NOT NULL DEFAULT 'Central',
    state TEXT NOT NULL DEFAULT 'All India',
    category TEXT NOT NULL DEFAULT 'Financial Assistance',
    target TEXT NOT NULL DEFAULT '',
    min_age INTEGER,
    max_age INTEGER,
    max_income INTEGER,
    requires_disability INTEGER DEFAULT 0,
    gender_req TEXT DEFAULT '',
    occupation_req TEXT DEFAULT '',
    last_verified TEXT DEFAULT '',
    verified INTEGER DEFAULT 1,
    verification_status TEXT DEFAULT 'pending'
);
CREATE TABLE IF NOT EXISTS scheme_translations (
    scheme_id INTEGER NOT NULL REFERENCES schemes(id) ON DELETE CASCADE,
    lang TEXT NOT NULL,
    field TEXT NOT NULL,
    value TEXT NOT NULL DEFAULT '',
    reviewed INTEGER DEFAULT 0,
    PRIMARY KEY (scheme_id, lang, field)
);
CREATE TABLE IF NOT EXISTS admin (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL
);
"""

# columns: name, dept, desc, simple, eligibility, benefits, documents, how, apply_url, source, level, state, category, target, min_age, max_age, max_income, disability, gender, occupation, verified
SEED = [
    ("Atal Pension Yojana", "Ministry of Finance / PFRDA",
     "A government-backed pension scheme for unorganised-sector workers. Subscribers joining at age 18-40 contribute monthly until age 60, then receive a fixed pension of Rs 1,000 to Rs 5,000 per month depending on the contribution chosen at entry.",
     "If you work in an informal job and join before age 40, you pay a small amount every month. After you turn 60, the government gives you a fixed pension every month for life.",
     "Indian citizen, age 18-40 at entry, with a savings bank account / Jan Dhan account. Aadhaar seeding is required for auto-debit in most banks.",
     "Guaranteed pension of Rs 1,000-Rs 5,000/month from age 60, spouse pension after subscriber's death, and nominee receives the accumulated corpus.",
     "Aadhaar card, savings/Jan Dhan bank account, mobile number linked to bank account.",
     "Visit your bank branch (or net-banking/mobile app of a participating bank), fill the APY registration form, choose pension amount, and give auto-debit consent.",
     "https://www.npscra.nsdl.co.in/", "https://www.india.gov.in/spotlight/atal-pension-yojana",
     "Central", "All India", "Senior Citizens", "Unorganised workers, all adults 18-40", 18, 40, None, 0, "", "", 1),
    ("Pradhan Mantri Vaya Vandana Yojana (PMVVY)", "LIC of India / Ministry of Finance",
     "A pension-cum-insurance scheme for citizens aged 60 and above, offering an assured return of 7.4% per annum (for policies sold in the current LIC tranche; check the LIC page for the rate applicable on your purchase date) for a term of 10 years.",
     "If you are 60 or older, you can pay one time and get a pension every month for 10 years. It is a safe pension plan from LIC.",
     "Indian citizen aged 60 years or above. No maximum age and no medical examination. Minimum purchase price and pension options are as per LIC terms.",
     "Monthly/quarterly pension at the assured rate for 10 years; on survival, purchase price is returned; on death during term, purchase price is paid to nominee.",
     "Aadhaar / age proof, PAN, bank account details.",
     "Buy online on the LIC PMVVY page or visit an LIC branch / CSC with documents and the purchase price.",
     "https://licindia.in/", "https://www.india.gov.in/spotlight/pradhan-mantri-vaya-vandana-yojana",
     "Central", "All India", "Senior Citizens", "Senior citizens aged 60+", 60, None, None, 0, "", "", 1),
    ("Indira Gandhi National Old Age Pension Scheme (IGNOAPS)", "Ministry of Rural Development (NSAP)",
     "Under the National Social Assistance Programme, central assistance of Rs 200/month is provided to BPL senior citizens aged 60-79 and Rs 500/month to those aged 80 and above. Most states add a top-up from state funds, so the total varies by state.",
     "If you are 60 or older and your family is very poor (below poverty line), the government gives you pension money every month to help with daily needs.",
     "Age 60 or above and belonging to a household below the poverty line (BPL) / eligible as per SECC or state criteria.State rules and top-up amounts differ.",
     "Central share Rs 200/month (60-79 years) or Rs 500/month (80+ years), plus state top-up where applicable, paid by DBT into bank/post-office account.",
     "Aadhaar, BPL/ration card or state eligibility proof, age proof, bank account, passport photo.",
     "Apply through your Gram Panchayat / municipality or state NSAP/online portal; forms are also available at CSCs. Approval is by the district/block authority.",
     "https://nsap.nic.in/", "https://nsap.nic.in/",
     "Central", "All India", "Senior Citizens", "Poor senior citizens 60+", 60, None, None, 0, "", "", 1),
    ("Ayushman Bharat Pradhan Mantri Jan Arogya Yojana (PM-JAY)", "National Health Authority",
     "PM-JAY provides a health cover of Rs 5 lakh per family per year for secondary and tertiary hospitalisation in empanelled public and private hospitals. Eligibility is based on SECC 2011 deprivation/categorical criteria (and extended categories notified by government); senior citizens aged 70+ are covered under Ayushman Vay Vandana enrolment irrespective of the earlier SECC list, as announced in 2024.",
     "Poor families and senior citizens aged 70 and above get free treatment up to Rs 5 lakh in a year at listed hospitals. Show your Ayushman card at the hospital for cashless treatment.",
     "Family identified under SECC criteria / state category lists, OR any senior citizen aged 70 years or above (Ayushman Vay Vandana card). Check your name/eligibility on the portal or at a CSC/hospital help desk.",
     "Cashless cover up to Rs 5 lakh per family per year for covered hospital treatments, including surgery, medicines and diagnostics as per package rates.",
     "Aadhaar of family members, ration/family ID as applicable, mobile number. For 70+ enrolment: Aadhaar-based e-KYC.",
     "Check eligibility on beneficiary.nha.gov.in or visit a CSC / empanelled hospital help desk for Aadhaar e-KYC and card generation.",
     "https://beneficiary.nha.gov.in/", "https://www.nha.gov.in/",
     "Central", "All India", "Healthcare", "Poor families; senior citizens 70+", None, None, None, 0, "", "", 1),
    ("PM-KISAN Samman Nidhi", "Ministry of Agriculture & Farmers Welfare",
     "PM-KISAN provides income support of Rs 6,000 per year, paid in three instalments of Rs 2,000, directly into the bank accounts of eligible landholding farmer families, subject to eligibility exclusions (e.g. income-tax payers, institutional land holders).",
     "Farmer families who own farm land get Rs 6,000 every year from the government, in three parts of Rs 2,000 each, directly in their bank account.",
     "All landholding farmer families with cultivable land in their name, subject to exclusion criteria (income tax payers, serving/retired government employees except MTS/Class IV/Group D, etc.). e-KYC is mandatory.",
     "Rs 6,000 per year in three Rs 2,000 instalments by DBT.",
     "Land records (khata/khatauni), Aadhaar, bank account, mobile number; complete e-KYC (OTP, biometric at CSC, or face authentication via app).",
     "Register on pmkisan.gov.in (New Farmer Registration) or at a CSC; then complete e-KYC and check beneficiary status online.",
     "https://pmkisan.gov.in/", "https://pmkisan.gov.in/",
     "Central", "All India", "Farmers", "Landholding farmer families", 18, None, None, 0, "", "farmer", 1),
    ("Pradhan Mantri Awas Yojana - Gramin (PMAY-G)", "Ministry of Rural Development",
     "PMAY-G provides assistance for construction/enhancement of a pucca house to households identified using SECC 2011 data and verified by Gram Sabhas. Assistance is up to Rs 1,20,000 in plain areas and Rs 1,30,000 in hilly/difficult areas (per current framework; see portal), released in instalments linked to construction stages, with convergence for toilet, LPG and electricity.",
     "Poor families in villages who do not have a proper house get money from the government to build a pukka house. The money comes step by step as the house is built.",
     "Household identified under SECC/permanent waitlist criteria, verified by the Gram Sabha; applicant should not own a pucca house/motorised vehicle/income-tax payer household as per exclusion criteria.",
     "Housing assistance as above in instalments via DBT, plus convergence benefits (toilet under SBM-G, LPG under Ujjwala, electricity).",
     "Aadhaar, bank account (Aadhaar-seeded), job card if applicable, land/house site details, affidavit/self-declaration as asked by Gram Panchayat.",
     "Wait-limit/selection is via the PMAY-G AwaasApp/portal list and Gram Sabha verification; contact your Gram Panchayat/BDO. Do not pay any intermediary.",
     "https://pmayg.nic.in/", "https://pmayg.nic.in/",
     "Central", "All India", "Housing", "Rural poor households without a pucca house", None, None, None, 0, "", "", 1),
    ("Pradhan Mantri Ujjwala Yojana (PMUY)", "Ministry of Petroleum & Natural Gas",
     "PMUY provides deposit-free LPG connections to adult women of eligible low-income households, identified through SECC/ration-card categories, with targeted subsidy support on refills as notified from time to time.",
     "Poor women get a free gas connection from the government. This helps cook food without smoke from wood or cow dung.",
     "Adult woman (18+) belonging to an eligible low-income household (SECC, ration card, SC/ST, PMAY-G, island/riverine, forest dweller, tea-garden worker, widow, etc. categories as notified). One connection per household.",
     "Deposit-free domestic LPG connection (initial security deposit borne by government/Oil Marketing Companies as per current scheme); refill subsidy support when notified.",
     "Aadhaar, ration card / eligibility proof, bank account, address proof, passport photo.",
     "Apply at an LPG distributor with the PMUY form and documents, or download the form from the PMUY website.",
     "https://www.pmuy.gov.in/", "https://www.pmuy.gov.in/",
     "Central", "All India", "Women", "Adult women in low-income households", 18, None, None, 0, "female", "", 1),
    ("Sukanya Samriddhi Yojana", "Ministry of Finance / India Post & banks",
     "A small-deposit scheme for the girl child under the Beti Bachao Beti Padhao campaign. A guardian can open an account for a girl below 10 years; deposits can be made for 15 years and the account matures at 21 years from opening or at marriage after age 18. The interest rate is notified quarterly by the government.",
     "For a baby girl below 10 years, parents can open a savings account in her name. Money saved here grows with interest and helps her education and future.",
     "Girl child below 10 years at account opening; only one account per girl and generally max two accounts per family (triplets excepted, as per rules).",
     "Interest-bearing savings (rate notified quarterly), tax benefits under 80C/EEE status as per prevailing rules (verify current tax rules).",
     "Girl's birth certificate, parent/guardian ID and address proof.",
     "Open at any post office or authorised bank branch with the SSY form and documents.",
     "https://www.nsiindia.gov.in/", "https://www.india.gov.in/spotlight/sukanya-samriddhi-yojana",
     "Central", "All India", "Women", "Girl child below 10 years (guardian applies)", None, 9, None, 0, "female", "student", 1),
    ("Pradhan Mantri Mudra Yojana (PMMY)", "Ministry of Finance / MUDRA",
     "PMMY provides collateral-free loans up to Rs 10 lakh to non-corporate, non-farm small/micro enterprises through banks, NBFCs and MFIs, categorised as Shishu (up to Rs 50,000), Kishore (Rs 50,001-5,00,000) and Tarun (Rs 5,00,001-10,00,000). A higher Tarun Plus limit up to Rs 20 lakh was announced for successful Tarun borrowers - check the portal for current limits.",
     "If you want to start a small business or grow your shop, you can get a bank loan without keeping gold or property as security.",
     "Non-farm micro/small enterprise owner (individual, proprietor, partnership, SHG, etc.) not availing finance from another source for the same purpose; bank credit appraisal applies.",
     "Collateral-free loan up to Rs 10 lakh (Shishu/Kishore/Tarun categories) at bank-decided interest rates.",
     "ID/address proof, business plan/project report, bank statements, quotation for machinery/vehicle as applicable.",
     "Apply on the Udyamimitra portal or directly at your bank branch / CSC.",
     "https://www.mudra.org.in/", "https://www.mudra.org.in/",
     "Central", "All India", "Employment", "Small business owners / self-employed", 18, None, None, 0, "", "", 1),
    ("Stand-Up India", "Ministry of Finance",
     "Stand-Up India facilitates bank loans between Rs 10 lakh and Rs 1 crore to at least one SC/ST borrower and one woman borrower per bank branch for setting up a greenfield enterprise in manufacturing, services, trading or allied agriculture.",
     "Women and people from SC/ST communities who want to start a new business can get a bank loan of 10 lakh to 1 crore rupees to start their work.",
     "SC/ST and/or woman entrepreneur aged 18+, for a first greenfield (new) enterprise; loan repayable in up to 7 years with moratorium up to 18 months as per guidelines.",
     "Composite loan Rs 10 lakh-1 crore (working capital + term loan), including optional handholding support.",
     "ID/address proof, category certificate (SC/ST), enterprise project plan, bank account.",
     "Apply on the Stand-Up Mitra portal, which connects you to a bank branch and handholding agencies.",
     "https://www.standupmitra.in/", "https://www.standupmitra.in/",
     "Central", "All India", "Employment", "Women and SC/ST entrepreneurs", 18, None, None, 0, "", "", 1),
    ("PM SVANidhi", "Ministry of Housing & Urban Affairs",
     "PM SVANidhi provides collateral-free working-capital loans to street vendors identified in the vendor survey / with a Certificate of vending / LoR. Loans progress in tranches (first up to Rs 10,000, then Rs 20,000 and Rs 50,000 on timely repayment history per current guidelines), with interest subsidy and cashback incentives.",
     "People who sell goods on the street with a cart or stall can get a small bank loan to buy stock. If you repay on time, you get a bigger loan next time.",
     "Street vendor in the municipal survey list, or holding a Certificate of Vending / Letter of Recommendation from the ULB; vendor's application is via the portal/CSC.",
     "Working capital loan (tranches up to Rs 10,000 / 20,000 / 50,000 as per guidelines), interest subsidy on timely repayment, digital-transaction cashback.",
     "Aadhaar, vendor survey ID / CoV / LoR, bank account, mobile number.",
     "Apply on pmsvanidhi.mohua.gov.in or at a CSC/ULB help desk; loan is sanctioned by the bank.",
     "https://pmsvanidhi.mohua.gov.in/", "https://pmsvanidhi.mohua.gov.in/",
     "Central", "All India", "Employment", "Street vendors", 18, None, None, 0, "", "", 1),
    ("National Scholarship Portal - Post Matric & Merit schemes", "Ministry of Electronics & IT / Education Ministries",
     "The National Scholarship Portal (NSP) is the single portal for many central scholarships (e.g. Post Matric scholarships for SC/ST/OBC/Minorities, Merit-cum-Means, and education-board merit scholarships). Amounts and criteria differ by scheme - read the scheme page on NSP for your category and class before applying.",
     "Students can apply online in one place for many government scholarships. Money helps pay for studies, books and hostel.",
     "Depends on the specific scheme: student category, class/course, marks and family-income ceiling as printed on that scheme's NSP page. Institute/school must be registered on NSP.",
     "Scholarship amount varies by scheme (tuition fee + maintenance allowance as per scheme norms), paid by DBT.",
     "Aadhaar, previous-year marksheet, income certificate, category certificate, fee receipt, bank account, bonafide certificate.",
     "Register on scholarships.gov.in, complete OTR (One Time Registration) with Aadhaar e-KYC as instructed, fill the form, and submit through your institute.",
     "https://scholarships.gov.in/", "https://scholarships.gov.in/",
     "Central", "All India", "Education", "Students (category & income as per scheme)", 5, None, 600000, 0, "", "student", 1),
    ("Pradhan Mantri Jeevan Jyoti Bima Yojana (PMJJBY)", "Ministry of Finance",
     "PMJJBY is a renewable one-year life insurance scheme offering Rs 2 lakh cover for death due to any reason, available to bank/post-office account holders aged 18-50. The premium (currently Rs 436/year as revised in 2022; check current rate) is auto-debited from the account.",
     "If you have a bank account and you are between 18 and 50 years old, you can join this insurance. If anything happens to you, your family gets 2 lakh rupees.",
     "Individual bank/post-office account holder, age 18-50, consent for auto-debit of premium; Aadhaar-seeding recommended.",
     "Life cover of Rs 2 lakh payable to nominee on death for any reason during the cover period.",
     "Savings bank/post-office account, Aadhaar, nominee details, consent form.",
     "Give consent at your bank/branch or via net-banking/mobile app; premium is auto-debited each year before 31 May.",
     "https://www.jansuraksha.gov.in/", "https://www.jansuraksha.gov.in/",
     "Central", "All India", "Financial Assistance", "Bank account holders aged 18-50", 18, 50, None, 0, "", "", 1),
    # --- Goa state schemes: UNVERIFIED samples (verified=0). Confirm on goa.gov.in ---
    ("Griha Aadhar Scheme (Goa) - SAMPLE, verify details", "Govt. of Goa",
     "A Goa state scheme under which financial assistance is provided to a homemaker (wife/mother) of eligible Goan families, subject to state-notified income and residency criteria. Amounts and rules are revised by the state from time to time - this entry is UNVERIFIED sample data.",
     "In Goa, the government gives money help every month to the woman homemaker of the family. This is sample information - please check the Goa government website for the latest amount and rules.",
     "UNVERIFIED sample: Goan resident homemaker of an eligible household as per Goa government criteria. Confirm income/residency rules on goa.gov.in.",
     "Monthly assistance as notified by the Govt. of Goa (amount UNVERIFIED in this sample).",
     "Residence proof, Aadhaar, bank account, ration/family details as asked by the department.",
     "Apply through the office notified by the Govt. of Goa / CSC - confirm the current procedure on goa.gov.in before applying.",
     "https://www.goa.gov.in/", "https://www.goa.gov.in/",
     "State", "Goa", "Women", "Women homemakers in Goa", 18, None, None, 0, "female", "", 0),
    ("Dayanand Social Security Scheme (Goa) - SAMPLE, verify details", "Govt. of Goa",
     "A Goa state monthly pension scheme for senior citizens and persons with disabilities (and other notified categories) meeting state criteria. Amounts/categories are revised by the state - this entry is UNVERIFIED sample data.",
     "Old and disabled persons in Goa get monthly pension money from the state government. This is sample information - please check the Goa government website for the latest rules.",
     "UNVERIFIED sample: senior citizens / divyangjan meeting Goa-notified age, income and residency criteria. Confirm on goa.gov.in.",
     "Monthly pension as notified by the Govt. of Goa (amount UNVERIFIED in this sample).",
     "Age proof, residence proof, income certificate, disability certificate (if applicable), bank account.",
     "Apply through the Directorate of Social Welfare, Goa / CSC - confirm on goa.gov.in.",
     "https://www.goa.gov.in/", "https://www.goa.gov.in/",
     "State", "Goa", "Senior Citizens", "Senior citizens and persons with disabilities in Goa", 60, None, None, 0, "", "", 0),
    # --- Added Milestone 4 from official department pages fetched 2026-12-27 ---
    ("ADIP Scheme - Aids and Appliances for Persons with Disabilities", "Dept. of Empowerment of Persons with Disabilities (DEPwD), Ministry of Social Justice & Empowerment",
     "The ADIP Scheme provides aids and assistive devices to persons with disabilities for empowerment, rehabilitation and independent living. It is a Central Sector Scheme operational since 1981, last revised on 26.09.2024, delivered through implementing agencies including ALIMCO, National Institutes, NGOs/VOs, hospitals and DDRCs. Confirm the currently applicable guidelines on the official page before applying.",
     "If you have a disability of 40% or more and your family income is low, the government can help you get a hearing aid, wheelchair, artificial limb, smartphone/magnifier or similar device - free or at half cost depending on income. Apply on the ARJUN portal or through the nearest implementing agency.",
     "Indian citizen of any age with a UDID card/enrolment number and disability certificate of at least 40%, plus Aadhaar. Monthly family income up to Rs 22,500 gets 100% subsidy; Rs 22,501-Rs 30,000 gets 50% subsidy. Generally not available for the same purpose within 3 years (shorter gap for young children as per guidelines).",
     "Financial assistance up to Rs 15,000 for aids/appliances once in 3 years; up to Rs 30,000 for high-end prostheses; subsidy up to Rs 50,000 for motorised tricycles/wheelchairs once in 5 years (age 16+, 80%+ disability as per guidelines).",
     "UDID card/enrolment number with disability certificate (minimum 40%), Aadhaar, income certificate (or BPL/MGNREGA/pension card or notarised affidavit as accepted by the agency), address proof, undertaking of not receiving the same aid in the last 3 years.",
     "Register on the ARJUN portal (adip.depwd.gov.in) and choose an implementing agency, or approach the nearest implementing agency / Pradhan Mantri Divyasha-Vayoshri Kendra (PMD-VK) / ALIMCO with documents for assessment and fitting.",
     "https://adip.depwd.gov.in/", "https://depwd.gov.in/en/adip-scheme/",
     "Central", "All India", "Persons with Disabilities", "Persons with disabilities (40%+) needing aids/appliances", None, None, 360000, 1, "", "", 1),
    ("UDID Card and Disability Certificate", "Dept. of Empowerment of Persons with Disabilities (DEPwD)",
     "The Unique Disability ID (UDID) project creates a national database for persons with disabilities. A UDID card and disability certificate are issued through the online portal by competent medical authorities notified by states/UTs. The card is a single pan-India document for identification and verification of disability, valid for availing government benefits and schemes. Fees are NIL and the plastic card is dispatched free by speed post.",
     "This is the government identity card for persons with disabilities. It proves your disability anywhere in India and helps you get benefits of other schemes. Applying is free - apply online, then a medical board checks your condition at a hospital.",
     "Any Indian citizen with any of the 21 disabilities recognised under the RPwD Act, 2016. A legal guardian may apply for a minor or a person unable to apply. Aadhaar details are required for adults as per the portal FAQ.",
     "Disability certificate and UDID card: white card below 40% disability, yellow card 40-79%, blue card 80% and above (as per portal FAQ). Permanent or temporary validity is decided by the medical authority.",
     "Coloured photo, signature/thumbprint, identity/address proof (Aadhaar), relevant medical records, and existing disability certificate if any.",
     "Apply online at swavlambancard.gov.in, choose your medical authority/hospital, attend the assessment by specialist doctors/medical board, then the card is generated and sent by speed post. Track status on the portal.",
     "https://www.swavlambancard.gov.in/", "https://depwd.gov.in/en/udid-scheme/",
     "Central", "All India", "Persons with Disabilities", "Persons with disabilities (21 RPwD categories)", None, None, None, 1, "", "", 1),
    ("Indira Gandhi National Disability Pension Scheme (Maharashtra)", "Social Justice & Special Assistance Dept., Govt. of Maharashtra / NSAP",
     "As per the Maharashtra Social Justice & Special Assistance Department page, a person with disability aged 18-79 years is eligible; Rs 300/month comes from the Central Government and Rs 1,200/month from the state-sponsored Sanjay Gandhi Niradhar Anudan Yojana, for a total of Rs 1,500/month. Note: some Maharashtra district pages report enhanced amounts from October 2025 - confirm the current amount and age/disability conditions at the Tehsil office before relying on figures here.",
     "In Maharashtra, a poor person with disability aged 18 to 79 gets pension money every month from the government to help with daily expenses. Apply at the Tehsil or Collector office.",
     "Person with disability aged 18-79 as per the department page, belonging to a below-poverty-line household (income/BPL condition will be checked by the office). District pages additionally mention disability-percentage conditions - confirm locally.",
     "Rs 1,500 per month in total as per the department page (Rs 300 central + Rs 1,200 state); district pages report a possible enhancement - verify current amount at the applying office.",
     "Disability certificate, BPL/income proof, age proof, residence proof, Aadhaar and bank account details (confirm exact list at the Tehsil/Sanjay Gandhi Yojana branch).",
     "Apply at the Collector's Office / Tehsildar's Office, Sanjay Gandhi Niradhar Anudan Yojana Branch, or Talathi Office; the scheme portal listed by the department is nsap.nic.in.",
     "https://nsap.nic.in/", "https://sjsa.maharashtra.gov.in/en/scheme/indira-gandhi-national-disability-pension-scheme/",
     "Central", "Maharashtra", "Persons with Disabilities", "Persons with disabilities in Maharashtra (BPL households)", 18, 79, None, 1, "", "", 1),
    ("Sanjay Gandhi Niradhar Anudan Yojana (Maharashtra)", "Social Justice & Special Assistance Dept., Govt. of Maharashtra",
     "Maharashtra's destitute-assistance scheme covers, among others, destitute men and women, orphaned children, all categories of persons with disabilities, persons unable to sustain themselves due to severe illnesses, destitute widows and other listed categories. The department page requires the beneficiary's name on the BPL list or family annual income up to Rs 21,000; district pages mention a higher income limit for disabled beneficiaries and enhanced amounts from October 2025 - confirm current conditions at the Tehsil office.",
     "In Maharashtra, poor and destitute people - including persons with disabilities who cannot support themselves - get monthly money help from the state government. Apply at the Tehsil or Collector office.",
     "Listed categories including all categories of disabled individuals; name on BPL list or family income up to Rs 21,000 per the department page (district pages mention Rs 50,000 for disabled beneficiaries - confirm locally). Permanent-resident and age conditions are checked by the office.",
     "Rs 1,500 per month as per the department page; some district pages report Rs 2,500/month for disabled beneficiaries from October 2025 - verify current amount when applying.",
     "Age proof, residence/domicile proof, income/BPL proof, disability/medical certificate where applicable, Aadhaar linked to bank account, bank passbook copy, photograph (confirm exact list at the applying office).",
     "Apply at the District Collector's Office / Tehsildar's Office (Sanjay Gandhi Niradhar Anudan Yojana branch) / Talathi Office, in person or through Setu / Maha E-Seva / Aaple Sarkar as instructed locally. Portal listed by the department: sas.mahait.org.",
     "https://sas.mahait.org/", "https://sjsa.maharashtra.gov.in/en/scheme/sanjay-gandhi-niradhar-anudan-yojana/",
     "State", "Maharashtra", "Financial Assistance", "Destitute persons incl. persons with disabilities in Maharashtra", 18, 65, None, 0, "", "", 1),
]


def get_conn():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def _migrate(conn):
    """Add columns/tables to pre-existing DBs without touching user data.
    verification_status is backfilled ONLY from the legacy verified flag
    (1 -> 'verified', 0 -> 'sample'); nothing unverified is upgraded."""
    cols = {r[1] for r in conn.execute("PRAGMA table_info(schemes)")}
    if "verification_status" not in cols:
        conn.execute("ALTER TABLE schemes ADD COLUMN verification_status TEXT DEFAULT 'pending'")
    # Repair v1 seed bug: verified held the date text, last_verified held 0/1.
    bad = conn.execute("SELECT id, verified, last_verified FROM schemes "
                       "WHERE typeof(verified)='text' AND last_verified IN ('0','1')").fetchall()
    for bid, bverified, blast in bad:
        conn.execute("UPDATE schemes SET verified=?, last_verified=? WHERE id=?",
                     (int(blast), bverified, bid))
    # One-time correction for rows a buggy earlier backfill marked 'sample'
    # despite verified=1 (only fires while no 'verified' row exists at all).
    if not conn.execute("SELECT 1 FROM schemes WHERE verification_status='verified' LIMIT 1").fetchone():
        conn.execute("UPDATE schemes SET verification_status='verified' WHERE verified=1")
    # Legacy backfill: only when NO row has a real status yet (prevents
    # flipping legitimately-'pending' rows on every restart).
    have = {r[0] for r in conn.execute("SELECT DISTINCT verification_status FROM schemes")}
    if not (have & {"verified", "sample"}) and conn.execute("SELECT COUNT(*) FROM schemes").fetchone()[0]:
        conn.execute("UPDATE schemes SET verification_status = CASE WHEN verified=1 THEN 'verified' ELSE 'sample' END")
    conn.execute("""CREATE TABLE IF NOT EXISTS scheme_translations (
        scheme_id INTEGER NOT NULL REFERENCES schemes(id) ON DELETE CASCADE,
        lang TEXT NOT NULL, field TEXT NOT NULL,
        value TEXT NOT NULL DEFAULT '', reviewed INTEGER DEFAULT 0,
        PRIMARY KEY (scheme_id, lang, field))""")


def _seed_translations(conn):
    """Insert draft translations (reviewed=0), idempotent via INSERT OR IGNORE."""
    try:
        from translations import SIMPLE, FULL
    except Exception:
        return
    names = {r[1]: r[0] for r in conn.execute("SELECT id, name FROM schemes")}
    rows = []
    for name, by_lang in SIMPLE.items():
        sid = names.get(name)
        if not sid:
            continue
        for lang, text in by_lang.items():
            rows.append((sid, lang, "simple_description", text, 0))
    for name, by_lang in FULL.items():
        sid = names.get(name)
        if not sid:
            continue
        for lang, fields in by_lang.items():
            for field, text in fields.items():
                rows.append((sid, lang, field, text, 0))
    conn.executemany(
        "INSERT OR IGNORE INTO scheme_translations (scheme_id,lang,field,value,reviewed) VALUES (?,?,?,?,?)",
        rows)


def init_db():
    conn = get_conn()
    conn.executescript(SCHEMA)
    _migrate(conn)
    # Insert any seed schemes not already present (fresh DBs seed all;
    # upgrading DBs gain only the newly added schemes, by exact name).
    existing_names = {r[0] for r in conn.execute("SELECT name FROM schemes")}
    missing = [s for s in SEED if s[0] not in existing_names]
    if missing:
        conn.executemany(
            """INSERT INTO schemes (name,department,description,simple_description,
               eligibility,benefits,documents,how_to_apply,apply_url,source_url,
               level,state,category,target,min_age,max_age,max_income,
               requires_disability,gender_req,occupation_req,last_verified,verified,verification_status)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            [s[:-1] + (TODAY, s[-1], "verified" if s[-1] == 1 else "sample") for s in missing],
        )
        conn.commit()
    conn.execute("DELETE FROM scheme_translations WHERE scheme_id NOT IN (SELECT id FROM schemes)")
    _seed_translations(conn)
    conn.commit()
    conn.close()


if __name__ == "__main__":
    init_db()
    print(f"Database ready at {DB_PATH}")
