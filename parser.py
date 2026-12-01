import json, re

def clean_expression(expr):
    expr = expr.lower()
    # 1. Numbers - English + Roman Urdu dono
    expr = expr.replace("zero", "0").replace("one", "1").replace("two", "2").replace("three", "3").replace("four", "4").replace("five", "5").replace("six", "6").replace("seven", "7").replace("eight", "8").replace("nine", "9").replace("ten", "10")
    expr = expr.replace("ek", "1").replace("do", "2").replace("teen", "3").replace("char", "4").replace("paanch", "5").replace("panch", "5")
    # 2. Power - Dono
    expr = expr.replace("ki power", "**").replace("power", "**").replace("to the power", "**")
    # 3. Fazool lafz hatao - English + Roman Urdu
    expr = expr.replace("what is", "").replace("what is the", "").replace("final answer", "").replace("when we", "").replace("when", "").replace("calculate", "")
    expr = expr.replace("kya hai", "").replace("keya ha", "").replace("batao", "").replace("hisab karo", "").replace("nikalo", "").replace("?", "")
    # 4. Add / Plus - Dono
    expr = expr.replace("add", "+").replace("plus", "+").replace("added to", "+")
    expr = expr.replace("jama", "+").replace("jama karo", "+").replace("aur", "+").replace("or", "+")
    # 5. Minus - Dono
    expr = expr.replace("minus", "-").replace("subtract", "-").replace("subtracted from", "-")
    expr = expr.replace("manfi", "-").replace("kam", "-")
    # 6. Multiply - Dono
    expr = expr.replace("multiple", "*").replace("multiply", "*").replace("multiplied by", "*").replace("times", "*").replace("into", "*")
    expr = expr.replace("zarab", "*").replace("guna", "*")
    # 7. Divide - Dono
    expr = expr.replace("divided by", "/").replace("divide", "/").replace("divided", "/")
    expr = expr.replace("taqseem", "/").replace("baant", "/")
    # 8. % wale
    expr = expr.replace("% of", "/100*").replace("%", "/100*")
    expr = expr.replace("of", "*").replace("ka", "").replace("ki", "")
    # 9. Bachay hue lafz
    expr = expr.replace("the", "").replace("is", "").replace("a", "").replace("an", "").replace("we", "").replace("final", "").replace("answer", "")
    return expr.strip()

def parse_llm_response(text, user_query):
    try:
        match = re.search(r'\{.*\}', text, re.DOTALL)
        if match:
            data = json.loads(match.group())
            action = data.get("action", "calculator")
            raw_input = str(data.get("input", ""))
            if "weather" in action.lower():
                return {"action": "weather", "input": raw_input or "Lahore"}
            return {"action": "calculator", "input": clean_expression(raw_input)}
    except:
        pass
    
    low = user_query.lower()
    if "weather" in low or "mausam" in low or "barish" in low or "rain" in low or "temperature" in low:
        city = low.replace("ka weather kya hai", "").replace("weather", "").replace("kya hai", "").replace("?", "").strip()
        if city == "" or city == "you:":
            city = "Lahore"
        return {"action": "weather", "input": city}
    
    return {"action": "calculator", "input": clean_expression(user_query), "fallback_used": True}