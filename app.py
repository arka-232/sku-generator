from datetime import datetime

from flask import Flask, redirect, render_template, request, url_for

from sku_generator import (CATEGORIES, COLOR_CODES, check_value,
                           generate_sku, make_code, make_unique)

app = Flask(__name__)
products = []


def find_product(name, brand, category, details):
    for product in products:
        if (product["name"].lower() == name.lower()
                and product["brand"].lower() == brand.lower()
                and product["category"] == category
                and product["details"] == details):
            return product
    return None


def show_page(form, error=None):
    new_sku = request.args.get("new")
    result = None
    for product in products:
        if product["sku"] == new_sku:
            result = product

    used_categories = []
    for product in products:
        if product["category"] not in used_categories:
            used_categories.append(product["category"])

    return render_template(
        "index.html",
        categories=CATEGORIES,
        colors=COLOR_CODES,
        products=list(reversed(products)),
        used_categories=used_categories,
        result=result,
        already=request.args.get("exists"),
        form=form,
        error=error,
    )


@app.route("/")
def home():
    return show_page({"category": request.args.get("category", "1")})


@app.route("/generate", methods=["POST"])
def generate():
    form = request.form
    key = form.get("category", "")
    name = form.get("name", "").strip()
    brand = form.get("brand", "").strip()

    if key not in CATEGORIES:
        return show_page(form, "Choose a category.")
    if make_code(name) == "" or make_code(brand) == "":
        return show_page(form, "Enter both a product name and a brand.")

    category = CATEGORIES[key]
    codes = []
    details = []
    labels = []
    number = 0
    for question, kind in category["questions"]:
        answer = form.get("answer_" + str(number), "")
        code = check_value(answer, kind)
        if code is None:
            return show_page(form, "Check this field: " + question)
        codes.append(code)
        details.append(answer.strip().lower().replace(" ", ""))
        labels.append(question.split(" (")[0])
        number = number + 1

    old = find_product(name, brand, category["name"], details)
    if old:
        return redirect(url_for("home", new=old["sku"], exists=1, category=key))

    base_sku = generate_sku(category["code"], brand, codes)
    sku = make_unique(base_sku, products)

    parts = [("Category", category["code"]), ("Brand", make_code(brand))]
    parts = parts + list(zip(labels, codes))
    if sku != base_sku:
        parts.append(("Copy no.", sku.split("-")[-1]))

    products.append({
        "name": name,
        "brand": brand,
        "category": category["name"],
        "details": details,
        "sku": sku,
        "parts": parts,
        "time": datetime.now().strftime("%d %b, %I:%M %p"),
    })

    return redirect(url_for("home", new=sku, category=key))


@app.route("/delete", methods=["POST"])
def delete():
    sku = request.form.get("sku")
    for product in products:
        if product["sku"] == sku:
            products.remove(product)
            break
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True) 