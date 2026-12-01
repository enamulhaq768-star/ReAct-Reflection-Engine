def reflect(error):
    if error["error_type"] == "division_by_zero":
        return {"can_retry": False, "message": "Division by zero is undefined."}
    else:
        return {"can_retry": True, "message": "Error hua, dobara try kar raha hun."}