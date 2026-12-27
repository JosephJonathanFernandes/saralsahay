"""Rule-based eligibility matching.

Never claims official eligibility. Returns matched / failed / manual
(needs verification) reasons per scheme so the UI can explain itself.
Missing optional profile fields never cause a hard rejection.
"""


def check_scheme(scheme, profile):
    """profile keys: age, income, gender, disability (bool), state, occupation.
    Returns dict: status ('likely'|'manual'|'unlikely'), matched[], failed[], manual[]"""
    matched, failed, manual = [], [], []

    # Age
    if scheme["min_age"] is not None or scheme["max_age"] is not None:
        age = profile.get("age")
        if age is None:
            manual.append("Age was not given - please check the age limit")
        else:
            ok = True
            if scheme["min_age"] is not None and age < scheme["min_age"]:
                failed.append(f"Minimum age is {scheme['min_age']} (you entered {age})")
                ok = False
            if scheme["max_age"] is not None and age > scheme["max_age"]:
                failed.append(f"Maximum age is {scheme['max_age']} (you entered {age})")
                ok = False
            if ok:
                matched.append(f"Age fits ({age} years)")

    # Income ceiling
    if scheme["max_income"]:
        income = profile.get("income")
        if income is None:
            manual.append(f"Check income limit: family income should be up to Rs {scheme['max_income']:,}")
        elif income <= scheme["max_income"]:
            matched.append(f"Income within limit (up to Rs {scheme['max_income']:,})")
        else:
            failed.append(f"Income limit is Rs {scheme['max_income']:,} - your income is higher")

    # Disability requirement
    if scheme["requires_disability"]:
        if profile.get("disability") is None:
            manual.append("This scheme is for persons with disabilities - certificate will be checked")
        elif profile["disability"]:
            matched.append("Disability criteria matches")
        else:
            failed.append("This scheme is only for persons with disabilities")

    # Gender requirement
    if scheme["gender_req"]:
        g = profile.get("gender")
        if not g:
            manual.append("Please confirm gender/category as required by this scheme")
        elif g == scheme["gender_req"]:
            matched.append("Category matches")
        else:
            failed.append("This scheme is for a specific category mentioned by the department")

    # State
    if scheme["state"] and scheme["state"] != "All India":
        st = profile.get("state")
        if not st:
            manual.append(f"This is a {scheme['state']} state scheme - confirm your state")
        elif st.lower() == scheme["state"].lower():
            matched.append(f"State matches ({scheme['state']})")
        else:
            failed.append(f"This is a {scheme['state']} state scheme")

    # Occupation hint (soft check -> manual, never hard-fail on occupation alone
    # except farmer schemes where land records are always verified manually)
    if scheme["occupation_req"]:
        occ = (profile.get("occupation") or "").lower()
        if not occ:
            manual.append("Occupation-related papers will be checked by the department")
        elif scheme["occupation_req"] in occ or occ in scheme["occupation_req"]:
            matched.append("Occupation matches")
        else:
            manual.append("Occupation-related papers will be checked by the department")

    # Always-manual items: documents, govt verification, caste/BPL lists
    manual.append("The government department will verify your documents and final eligibility")

    # "What to verify before applying" - concrete, scheme-specific steps
    verify_before = []
    try:
        docs = scheme["documents"]
    except Exception:
        docs = ""
    if docs:
        verify_before.append("Keep these documents ready: " + " ".join(str(docs).split())[:220])
    try:
        src = scheme["source_url"]
    except Exception:
        src = ""
    if src:
        verify_before.append(f"Re-check the latest rules on the official source before applying: {src}")
    verify_before.append("Ask at the nearest CSC / Gram Panchayat / bank branch if any document is unclear - do not pay any intermediary")
    verify_before.append("This result is only a possible match, not government approval")

    if failed:
        status = "unlikely"
    elif manual and len(manual) <= 1 and matched:
        status = "likely"
    elif matched:
        status = "likely"
    else:
        status = "manual"
    # If only the generic manual note remains and nothing matched/failed, it's 'manual'
    if not matched and not failed:
        status = "manual"
    # de-duplicate while preserving order
    manual = list(dict.fromkeys(manual))
    return {"scheme": scheme, "status": status, "matched": matched,
            "failed": failed, "manual": manual, "verify_before": verify_before}
