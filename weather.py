import requests, difflib

def get_weather(city):
    try:
        geo = requests.get(f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=5", timeout=10).json()
        if "results" not in geo:
            return {"status": "error", "error_type": "city_not_found", "message": "City nahi mili"}
        pak_city = None
        for r in geo["results"]:
            if r.get("country") == "Pakistan":
                pak_city = r
                break
        if pak_city is None:
            return {"status": "error", "error_type": "city_not_found", "message": "City Pakistan me nahi mili"}
        real_name = pak_city["name"]
        sim = difflib.SequenceMatcher(None, city.lower(), real_name.lower()).ratio()
        # Sawat vs Swat - 80% milta hai to success maan lo
        if city.lower() != real_name.lower() and sim < 0.8:
            return {"status": "error", "error_type": "city_not_found", "message": f"City '{city}' nahi mili", "suggestion": real_name}
        lat = pak_city["latitude"]
        lon = pak_city["longitude"]
        w = requests.get(f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m&timezone=auto", timeout=10).json()
        temp = w["current"]["temperature_2m"]
        return {"status": "success", "result": f"{real_name} me abhi temperature {temp}°C hai"}
    except Exception as e:
        return {"status": "error", "error_type": "network", "message": str(e)}