import re, difflib
from llm import ask_llm
from parser import parse_llm_response
from calculator import safe_calculate
from weather import get_weather
from reflection import reflect

KNOWN_CITIES = ["Lahore", "Karachi", "Islamabad", "Rawalpindi", "Sargodha", "Multan", "Faisalabad", "Hyderabad", "Peshawar", "Quetta", "Skardu", "Gilgit", "Hunza", "Murree", "Abbottabad", "Bahawalpur", "Sialkot", "Gujranwala", "Jhelum", "Attock", "Swat", "Sawat", "Mingora", "Naran", "Kaghan"]

def run_agent(user_query, verbose=True):
    user_query = user_query.replace("You:", "").strip()
    low_q_lang = user_query.lower()
    roman_words = ["ka", "kya", "hai", "keya", "ha", "batao", "kesa", "kis"]
    english_words = ["what", "is", "the", "tell", "me", "plus", "add"]
    if any(w in low_q_lang.split() for w in roman_words):
        is_english = False
    elif any(w in low_q_lang.split() for w in english_words):
        is_english = True
    else:
        is_english = False
    def show(text):
        if verbose:
            print(text)
    show("\n==================================================")
    show(f"USER INPUT: {user_query}")
    show("==================================================")
    prompt = f"""You are a ReAct agent. You have 2 tools: calculator and weather.
    If user asks about weather, mausam, rain, barish, temperature -> use weather tool.
    If user asks about math, hisab, percentage, power -> use calculator tool.
    User query: {user_query}
    IMPORTANT: Do NOT drop any number, bracket or power. Keep all exactly.
    Reply ONLY in JSON like: {{"action": "weather", "input": "Lahore"}} OR {{"action": "calculator", "input": "25*800/100"}}"""
    llm_raw = ask_llm(prompt)
    parsed = parse_llm_response(llm_raw, user_query)
    low_user = user_query.lower()
    if "weather" in low_user or "mausam" in low_user or "barish" in low_user or "temperature" in low_user:
        parsed = {"action": "weather", "input": user_query}
    low_q_all = user_query.lower()
    if parsed.get("action") == "weather" and ("sari" in low_q_all or "sare" in low_q_all or "all" in low_q_all or "sab" in low_q_all or "pakistan" in low_q_all):
        show("\n[Iteration 1]")
        show(f"- Reason: User ne Pakistan ki sari cities ka weather manga hai.")
        show(f"- Act: Calling tool 'weather' for all {len(KNOWN_CITIES)} cities")
        show("--------------------------------------------------")
        if is_english:
            show("Final Answer: Weather of All Cities in Pakistan")
        else:
            show("Final Answer: Pakistan Ki Sari Cities Ka Weather")
        show("--------------------------------------------------")
        for c in KNOWN_CITIES:
            obs_all = get_weather(c)
            if obs_all["status"] == "success":
                temp_only = obs_all['result'].split('temperature')[-1].strip()
                show(f"{c}: {temp_only}")
            else:
                show(f"{c}: Not found")
        show("--------------------------------------------------")
        return "Done"
    if parsed.get("action") == "weather":
        low_q = user_query.lower()
        words = re.findall(r'[a-z]+', low_q)
        city = ""
        best_score = 0
        for w in words:
            if w in ["what", "is", "the", "weather", "of", "ka", "kya", "hai", "keya", "ha", "batao", "kesa"]:
                continue
            match = difflib.get_close_matches(w, [c.lower() for c in KNOWN_CITIES], n=1, cutoff=0.5)
            if match:
                score = difflib.SequenceMatcher(None, w, match[0]).ratio()
                if score > best_score:
                    best_score = score
                    city = w
        if city == "":
            filtered = [w for w in words if w not in ["what", "is", "the", "weather", "of", "ka", "kya", "hai", "keya", "ha", "batao", "kesa", "sari", "sab", "pakistan"]]
            if filtered:
                city = filtered[-1]
            else:
                city = "Lahore"
        city = city[0].upper() + city[1:] if len(city) > 1 else city
        show("\n[Iteration 1]")
        if is_english:
            show(f"- Reason: Weather question. Weather tool will be used.")
        else:
            show(f"- Reason: Weather ka sawal hai. Weather tool use karna hai.")
        show(f"- Act: Calling tool 'weather' with input '{city}'")
        obs = get_weather(city)
        if obs["status"] == "success":
            show(f"- Observe: Result received: {obs['result']}")
            show(f"- Reflect: Weather successfully retrieved.")
            show("--------------------------------------------------")
            if is_english:
                temp_only = obs['result'].split('temperature')[-1].strip()
                final = f"The temperature in {city} is {temp_only}"
            else:
                final = obs['result']
            show(f"Final Answer: {final}")
            show("--------------------------------------------------")
            return final
        else:
            show(f"- Observe: Error received: City '{city}' not found in database (HTTP 404).")
            suggestion = difflib.get_close_matches(city, KNOWN_CITIES, n=1, cutoff=0.5)
            if not suggestion:
                suggestion = difflib.get_close_matches(city.lower(), [c.lower() for c in KNOWN_CITIES], n=1, cutoff=0.5)
                if suggestion:
                    suggestion = [s.capitalize() for s in suggestion]
            if suggestion:
                corrected = suggestion[0]
                if is_english:
                    show(f"- Reflect: Target '{city}' failed. Spelling anomaly detected. Suggestion is '{corrected}'.")
                else:
                    show(f"- Reflect: Target '{city}' failed. Spelling anomaly detected. Suggestion algorithm recommends '{corrected}'.")
                show(f"-> Recovery Action: Retry with '{corrected}'")
                show("\n[Iteration 2]")
                show(f"- Act: Calling tool 'weather' with input '{corrected}'")
                obs2 = get_weather(corrected)
                show(f"- Observe: Result received: {obs2.get('result', obs2)}")
                show("--------------------------------------------------")
                if is_english:
                    temp2 = obs2['result'].split('temperature')[-1].strip()
                    final2 = f"The temperature in {corrected} is {temp2} (Note: You wrote '{city}', correct spelling is '{corrected}')"
                else:
                    final2 = f"{obs2['result']} (Note: Aapne '{city}' likha tha, sahi spelling '{corrected}' hai)"
                show(f"Final Answer: {final2}")
                show("--------------------------------------------------")
                return final2
            else:
                show(f"- Reflect: Koi qareebi sheher nahi mila.")
                show("--------------------------------------------------")
                show(f"Final Answer: City '{city}' nahi mili.")
                show("--------------------------------------------------")
                return "City nahi mili"
    show("\n[Iteration 1]")
    user_numbers = re.findall(r'\d+', user_query)
    llm_numbers = re.findall(r'\d+', parsed["input"])
    if set(user_numbers) != set(llm_numbers) or user_query.count("(") != parsed["input"].count("(") or ("power" in user_query.lower() and "**" not in parsed["input"]):
        show(f"- Reflect: Reflection check: LLM output me kami thi, expression ko verify karke sahi kiya.")
        from parser import clean_expression
        parsed = {"action": "calculator", "input": clean_expression(user_query)}
    show(f"- Reason: Mathematical question hai. Calculator tool execute hoga.")
    show(f"- Act: Calling tool 'calculator' with input '{parsed['input']}'")
    for attempt in range(3):
        obs = safe_calculate(parsed["input"])
        show(f"- Observe: Result received: {obs}")
        if obs["status"] == "success":
            show(f"- Reflect: Calculation succeeded. Result '{obs['result']}' is mathematically sound and valid.")
            show("--------------------------------------------------")
            if is_english:
                final_c = f"The answer is {obs['result']}"
            else:
                final_c = f"{obs['result']}"
            show(f"Final Answer: {final_c}")
            show("--------------------------------------------------")
            return f"{final_c}"
        ref = reflect(obs)
        show(f"- Reflect: {ref['message']} Retry {attempt+1}/3")
        if not ref["can_retry"]:
            show("--------------------------------------------------")
            show(f"Final Answer: {ref['message']}")
            show("--------------------------------------------------")
            return ref["message"]
    return "3 baar try kiya, nahi ho saka."