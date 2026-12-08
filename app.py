from flask import Flask, render_template, request, jsonify
import json
import os
from dotenv import load_dotenv
from google import genai
import time
import os
from dotenv import load_dotenv
# =========================================================
# APP SETUP
# =========================================================

app = Flask(__name__)

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=API_KEY) if API_KEY else None

if not API_KEY:
    print("WARNING: GEMINI_API_KEY not found in .env file")

client = genai.Client(api_key=API_KEY) if API_KEY else None

MODEL = "gemini-3.6-flash"


# =========================================================
# LOAD PRODUCTS
# =========================================================

PRODUCT_FILE = "documents/shop.json"


def load_products():

    try:

        with open(PRODUCT_FILE, "r", encoding="utf-8") as file:

            data = json.load(file)

        return data.get("products", [])

    except Exception as error:

        print("PRODUCT FILE ERROR:", error)

        return []


products = load_products()

print("========================================")
print("SmartCart Store")
print("Products loaded:", len(products))
print("========================================")


# =========================================================
# PRODUCT SEARCH
# =========================================================

def find_matching_products(question):

    question = question.lower().strip()

    # Remove common words
    stop_words = {
        "show",
        "me",
        "give",
        "find",
        "search",
        "the",
        "some",
        "please",
        "i",
        "want",
        "need",
        "for",
        "available",
        "do",
        "you",
        "have",
        "what",
        "which",
        "are",
        "is",
        "there",
        "any",
        "can",
        "tell"
    }

    words = question.split()

    search_words = []

    for word in words:

        if word not in stop_words:
            search_words.append(word)

    matched_products = []

    # =====================================================
    # SEARCH EACH PRODUCT
    # =====================================================

    for product in products:

        name = str(product.get("name", "")).lower()
        brand = str(product.get("brand", "")).lower()
        category = str(product.get("category", "")).lower()
        color = str(product.get("color", "")).lower()
        description = str(product.get("description", "")).lower()

        product_text = (
            name + " " +
            brand + " " +
            category + " " +
            color + " " +
            description
        )

        matched = True

        # =================================================
        # EVERY SEARCH WORD MUST MATCH
        # =================================================

        for word in search_words:

            # shoes / shoe
            if word == "shoes" or word == "shoe":

                if "shoe" not in product_text:

                    matched = False
                    break

            # phones / phone / mobile
            elif (
                word == "phones"
                or word == "phone"
                or word == "mobiles"
                or word == "mobile"
            ):

                if (
                    "phone" not in product_text
                    and "mobile" not in product_text
                ):

                    matched = False
                    break

            # laptops / laptop
            elif word == "laptops" or word == "laptop":

                if "laptop" not in product_text:

                    matched = False
                    break

            # tablets / tablet
            elif word == "tablets" or word == "tablet":

                if "tablet" not in product_text:

                    matched = False
                    break

            # earbuds / earbud
            elif word == "earbuds" or word == "earbud":

                if "earbud" not in product_text:

                    matched = False
                    break

            # gaming
            elif word == "gaming":

                if "gaming" not in product_text:

                    matched = False
                    break

            # otherwise normal word matching
            elif word not in product_text:

                matched = False
                break

        # =================================================
        # ADD PRODUCT ONLY IF ALL WORDS MATCH
        # =================================================

        if matched:

            matched_products.append(product)

    return matched_products


# =========================================================
# GEMINI RESPONSE
# =========================================================

def generate_ai_response(question, matched_products):

    if not client:

        return "SmartCart AI is not configured correctly. Please check your GEMINI_API_KEY."

    product_information = ""

    if matched_products:

        for product in matched_products:

            product_information += f"""
Product:
Name: {product.get("name")}
Brand: {product.get("brand")}
Category: {product.get("category")}
Color: {product.get("color", "Not specified")}
Price: ₹{product.get("price")}
Stock: {product.get("stock")}
Description: {product.get("description")}
"""

    else:

        product_information = "No matching products were found."



    prompt = f"""
You are SmartCart Store's professional shopping assistant.

Customer question:
{question}

Matching products:
{product_information}

Rules:

1. Answer naturally and conversationally.
2. If matching products exist, briefly introduce the results.
3. Do not describe individual products.
4. Do not list product names, prices, stock or specifications
   in your text response.
5. The frontend will display product details separately
   in individual product cards.
6. Never invent products, prices or availability.
7. If no matching products are found, politely explain that
   no matching products are available.
8. Keep your response within 1-2 short sentences.
"""

    try:

        response = client.models.generate_content(
            model=MODEL,
            contents=prompt
        )

        if response and response.text:

            return response.text

        return "Sorry, I couldn't generate an answer."

    except Exception as error:

        print("GEMINI ERROR:", error)

        return "Sorry, I couldn't process your request right now."


# =========================================================
# HOME
# =========================================================

@app.route("/")
def home():

    return render_template(
        "index.html",
        products=products
    )
@app.route("/product/<int:product_id>")
def product_detail(product_id):

    product = next(
        (
            p for p in products
            if p.get("id") == product_id
        ),
        None
    )

    if product is None:
        return "Product not found", 404

    return render_template(
        "product.html",
        product=product
    )
# =========================================================
# CHAT
# =========================================================


@app.route("/chat", methods=["POST"])
def chat():

    try:

        total_start = time.perf_counter()

        data = request.get_json()

        question = data.get("question", "").strip() if data else ""

        if not question:
            return jsonify({
                "answer": "Please enter a question.",
                "products": []
            })

        print("\n========== CHAT PERFORMANCE ==========")

        # PRODUCT SEARCH
        search_start = time.perf_counter()

        matched_products = find_matching_products(question)

        search_time = time.perf_counter() - search_start

        print(f"Product search: {search_time:.3f} seconds")

        # GEMINI RESPONSE
        gemini_start = time.perf_counter()

        answer = generate_ai_response(
            question,
            matched_products
        )

        gemini_time = time.perf_counter() - gemini_start

        print(f"Gemini response: {gemini_time:.3f} seconds")

        # TOTAL TIME
        total_time = time.perf_counter() - total_start

        print(f"Total response: {total_time:.3f} seconds")

        print("======================================")

        return jsonify({
            "answer": answer,
            "products": matched_products
        })

    except Exception as error:

        print("CHAT ERROR:", error)

        return jsonify({
            "answer": "Sorry, something went wrong.",
            "products": []
        }), 500


# =========================================================
# RUN SERVER
# =========================================================

if __name__ == "__main__":

    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )