COLOR_CODES = {
    "black": "BLK",
    "white": "WHT",
    "blue": "BLU",
    "red": "RED",
    "green": "GRN",
    "yellow": "YLW",
    "pink": "PNK",
    "grey": "GRY",
    "brown": "BRN",
}

CATEGORIES = {
    "1": {
        "name": "Footwear",
        "code": "FOO",
        "questions": [("Color", "color"), ("Shoe size (1-50)", "shoe_size")],
    },
    "2": {
        "name": "Shirt / T-Shirt",
        "code": "CLO",
        "questions": [
            ("Type (Shirt or T-Shirt)", "text"),
            ("Color", "color"),
            ("Size (S, M, L, XL, XXL)", "cloth_size"),
        ],
    },
    "3": {
        "name": "Grocery",
        "code": "GRO",
        "questions": [("Item type (e.g. Salt)", "text"), ("Weight (e.g. 500g, 1kg)", "weight")],
    },
    "4": {
        "name": "Skin Care",
        "code": "SKN",
        "questions": [("Product type (e.g. Cream)", "text"), ("Volume (e.g. 50ml, 1l)", "volume")],
    },
    "5": {
        "name": "Mobile / Laptop",
        "code": "ELE",
        "questions": [("Model (e.g. Galaxy S24)", "model"), ("Storage (e.g. 128GB, 1TB)", "storage"), ("Color", "color")],
    },
    "6": {
        "name": "Jeans / Trousers",
        "code": "JNS",
        "questions": [("Color", "color"), ("Waist size (24-50)", "waist_size")],
    },
    "7": {
        "name": "Beverages",
        "code": "BEV",
        "questions": [("Drink type (e.g. Juice)", "text"), ("Volume (e.g. 250ml, 1l)", "volume")],
    },
    "8": {
        "name": "Personal Care (soap, shampoo, toothpaste)",
        "code": "PER",
        "questions": [("Product type (e.g. Soap)", "text"), ("Weight or volume (e.g. 100g, 200ml)", "weight_or_volume")],
    },
    "9": {
        "name": "Stationery",
        "code": "STA",
        "questions": [("Item type (e.g. Pen)", "text"), ("Color", "color"), ("Pieces in pack (e.g. 10)", "number")],
    },
    "10": {
        "name": "Home & Kitchen",
        "code": "HOM",
        "questions": [("Item type (e.g. Bottle)", "text"), ("Material (e.g. Steel)", "text"), ("Color", "color")],
    },
    "11": {
        "name": "Books",
        "code": "BOK",
        "questions": [("Book title", "model"), ("Edition number (e.g. 3)", "number")],
    },
}

def make_code(text, length=3):
    clean = ""
    for character in text:
        if character.isalnum():
            clean = clean + character
    return clean[:length].upper()

def check_value(value, kind):
    value = value.strip().lower()

    if make_code(value) == "":
        return None

    if kind == "text":
        return make_code(value)

    if kind == "color":
        return COLOR_CODES.get(value, make_code(value))

    if kind == "shoe_size":
        if value.isdecimal() and 1 <= int(value) <= 50:
            return value.zfill(2)
        return None

    if kind == "cloth_size":
        if value in ["s", "m", "l", "xl", "xxl"]:
            return value.upper()
        return None

    if kind == "weight":
        return check_measure(value, ["kg", "g"])

    if kind == "volume":
        return check_measure(value, ["ml", "l"])

    if kind == "model":
        return make_code(value, 10)

    if kind == "storage":
        return check_measure(value, ["gb", "tb"])

    if kind == "weight_or_volume":
        return check_measure(value, ["kg", "g", "ml", "l"])

    if kind == "waist_size":
        if value.isdecimal() and 24 <= int(value) <= 50:
            return value
        return None

    if kind == "number":
        if value.isdecimal() and int(value) > 0:
            return value.zfill(2)
        return None

    return None

def check_measure(value, units):
    value = value.replace(" ", "")
    for unit in units:
        if value.endswith(unit):
            number = value[:-len(unit)]
            if number.replace(".", "", 1).isdecimal() and float(number) > 0:
                return value.upper()
    return None

def generate_sku(category_code, brand, value_codes):
    parts = [category_code, make_code(brand)] + value_codes
    return "-".join(parts)

def make_unique(base_sku, history):
    used = []
    for product in history:
        used.append(product["sku"])

    new_sku = base_sku
    number = 2
    while new_sku in used:
        new_sku = base_sku + "-" + str(number).zfill(2)
        number = number + 1
    return new_sku

def ask_text(question):
    while True:
        answer = input(question + ": ").strip()
        if make_code(answer) != "":
            return answer
        print("This cannot be empty. Please try again.")

def ask_category():
    print("\nChoose a category:")
    for number, category in CATEGORIES.items():
        print(number, "-", category["name"])

    while True:
        choice = input("Enter number: ").strip()
        if choice in CATEGORIES:
            return CATEGORIES[choice]
        print("Wrong choice. Please try again.")

def add_product(history):
    category = ask_category()
    name = ask_text("Product name")
    brand = ask_text("Brand")

    value_codes = []
    details = []

    for question, kind in category["questions"]:
        while True:
            answer = input(question + ": ")
            code = check_value(answer, kind)
            if code is not None:
                break
            print("Invalid value. Please try again.")
        value_codes.append(code)
        details.append(answer.strip().lower().replace(" ", ""))

    for product in history:
        if (product["name"].lower() == name.lower()
                and product["brand"].lower() == brand.lower()
                and product["category"] == category["name"]
                and product["details"] == details):
            print("\nThis product already exists. SKU:", product["sku"])
            return

    base_sku = generate_sku(category["code"], brand, value_codes)
    sku = make_unique(base_sku, history)

    product = {
        "name": name,
        "brand": brand,
        "category": category["name"],
        "details": details,
        "sku": sku,
    }
    history.append(product)
    print("\nGenerated SKU:", sku)

def show_history(history):
    if len(history) == 0:
        print("\nNo products yet.")
        return

    print("\n--- SKU HISTORY ---")
    for product in history:
        print(product["sku"], "|", product["name"], "|",
              product["brand"], "|", product["category"])

def main():
    history = []

    while True:
        print("\n===== SKU GENERATOR =====")
        print("1 - Add product")
        print("2 - Show history")
        print("3 - Exit")
        choice = input("Your choice: ").strip()

        if choice == "1":
            add_product(history)
        elif choice == "2":
            show_history(history)
        elif choice == "3":
            print("Goodbye!")
            break
        else:
            print("Please enter 1, 2 or 3.")

if __name__ == "__main__":
    main()
