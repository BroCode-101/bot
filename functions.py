def parse_expense(text: str):
    if "-" not in text:
        return None, None, "Format: category-amount"

    parts = text.split("-")
    if len(parts) != 2:
        return None, None, "Format: category-amount"

    category = parts[0].strip()
    amount = parts[1].strip()

    if category == "" or amount == "":
        return None, None, "Format: category-amount"

    if not amount.replace(".", "", 1).isdigit():
        return None, None, "Amount must be a number."

    return category, float(amount), None
