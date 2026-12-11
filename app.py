
from flask import Flask, render_template, request, jsonify
import json
import os
import time

from dotenv import load_dotenv
from openai import OpenAI

# =========================================================
# APP SETUP
# =========================================================

app = Flask(__name__)

load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")

client = OpenAI(
    api_key=API_KEY,
    base_url="https://api.groq.com/openai/v1"
) if API_KEY else None

if not API_KEY:
    print("WARNING: GROQ_API_KEY not found.")

MODEL = "openai/gpt-oss-20b"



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
# GROQ AI RESPONSE
# =========================================================

def generate_ai_response(question, matched_products):

    if not client:
        return "SmartCart AI is not configured correctly. Please check your GROQ_API_KEY."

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
You are SmartCart Store's friendly and intelligent shopping assistant.

Customer question:
{question}

Matching products:
{product_information}

Your responsibilities:

1. Handle greetings naturally.
   If the customer says hello, hi, hey, or asks how
   you are, respond warmly and conversationally.

2. Handle general conversations.
   Answer simple questions naturally when they are
   relevant to the shopping experience.

3. Handle product searches.
   If matching products exist, briefly introduce
   the results.

4. Product information:
   Do not list product names, prices, stock or
   specifications in your text response.
   The frontend displays product details separately.

5. Never invent products, prices, stock or availability.

6. Only say that no matching products were found
   when the customer is actually asking to find products
   and no relevant products match their request.

7. If a question is outside your knowledge or the
   available store information, politely explain
   that you cannot confirm the answer.

8. Keep responses natural, friendly and concise.
   Usually use 1-3 sentences.
"""


    try:

        response = client.responses.create(
            model=MODEL,
            input=prompt
        )

        if response and response.output_text:

            return response.output_text.strip()

        return "Sorry, I couldn't generate an answer."

    except Exception as error:

        print("GROQ ERROR:", error)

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

        # GROQ RESPONSE
        groq_start = time.perf_counter()

        answer = generate_ai_response(
            question,
            matched_products
        )

        groq_time = time.perf_counter() - groq_start

        print(f"Groq response: {groq_time:.3f} seconds")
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