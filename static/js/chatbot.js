
// OPEN AND CLOSE CHATBOT

function toggleChat() {

    const chatWidget = document.getElementById("chat-widget");

    const chatbotButton = document.getElementById("chatbot-button");

    if (chatWidget.style.display === "flex") {

        chatWidget.style.display = "none";

        chatbotButton.style.display = "block";

    } else {

        chatWidget.style.display = "flex";

        chatbotButton.style.display = "none";

    }

}

/* =====================================
   SMARTCART CHATBOT
===================================== */

// OPEN AND CLOSE CHATBOT

function toggleChat() {

    const chatWidget = document.getElementById("chat-widget");
    const chatbotButton = document.getElementById("chatbot-button");

    if (chatWidget.style.display === "flex") {

        chatWidget.style.display = "none";
        chatbotButton.style.display = "block";

    } else {

        chatWidget.style.display = "flex";
        chatbotButton.style.display = "none";

        document.getElementById("user-input").focus();
    }
}


// =====================================
// CHAT ELEMENTS
// =====================================

const chatContainer = document.getElementById("chat-container");

const userInput = document.getElementById("user-input");

const sendButton = document.getElementById("send-btn");


// =====================================
// CREATE MESSAGE BUBBLES
// =====================================

function addMessage(text, sender) {

    const message = document.createElement("div");

    message.className = `message ${sender}-message`;

    const messageText = document.createElement("div");

    messageText.className = "message-text";

    messageText.textContent = text;

    message.appendChild(messageText);

    chatContainer.appendChild(message);

    chatContainer.scrollTop = chatContainer.scrollHeight;

}


// =====================================
// SHOW LOADING MESSAGE
// =====================================

function showLoading() {

    const loading = document.createElement("div");

    loading.className = "message bot-message loading-message";

    loading.id = "bot-loading";

    loading.textContent = "SmartCart is thinking...";

    chatContainer.appendChild(loading);

    chatContainer.scrollTop = chatContainer.scrollHeight;

}


function removeLoading() {

    const loading = document.getElementById("bot-loading");

    if (loading) {
        loading.remove();
    }

}


// =====================================
// DISPLAY MATCHING PRODUCTS
// =====================================


function displayProducts(products) {

    if (!products || products.length === 0) {
        return;
    }

    const resultsContainer = document.createElement("div");

    resultsContainer.className = "product-results";

    const heading = document.createElement("h4");

    heading.textContent = `Found ${products.length} matching product(s)`;

    resultsContainer.appendChild(heading);


    products.forEach(product => {

        // Make the entire product card clickable
        const card = document.createElement("a");

        card.className = "chat-product-card";

        card.href = `/product/${encodeURIComponent(product.id)}`;

        card.setAttribute(
            "aria-label",
            `View ${product.name}`
        );


        // Product image
        const image = document.createElement("img");

        image.src = product.image || "";

        image.alt = product.name || "Product";

        image.className = "chat-product-image";

        image.loading = "lazy";

        image.addEventListener("error", () => image.remove());

        if (product.image) {
            card.appendChild(image);
        }


        // Product details
        const details = document.createElement("div");

        details.className = "chat-product-details";


        const name = document.createElement("h4");

        name.textContent = product.name;

        details.appendChild(name);


        const brand = document.createElement("p");

        brand.textContent = `${product.brand} · ${product.category}`;

        details.appendChild(brand);


        if (product.color) {

            const color = document.createElement("p");

            color.textContent = `Color: ${product.color}`;

            details.appendChild(color);

        }


        const price = document.createElement("strong");

        price.textContent = `₹${Number(product.price).toLocaleString("en-IN")}`;

        details.appendChild(price);


        const stock = document.createElement("p");

        stock.textContent = product.stock > 0
            ? `${product.stock} available`
            : "Out of stock";

        details.appendChild(stock);


        // Short product description
        if (product.description) {

            const description = document.createElement("p");

            description.className = "chat-product-description";

            description.textContent = product.description;

            details.appendChild(description);

        }


        card.appendChild(details);

        resultsContainer.appendChild(card);

    });


    chatContainer.appendChild(resultsContainer);

    chatContainer.scrollTop = chatContainer.scrollHeight;

}



// =====================================
// SEND MESSAGE TO FLASK BACKEND
// =====================================

async function sendMessage() {

    const question = userInput.value.trim();

    if (!question) {
        return;
    }


    // Display customer message

    addMessage(question, "user");

    userInput.value = "";


    // Disable button while processing

    sendButton.disabled = true;

    userInput.disabled = true;


    showLoading();


    try {

        const response = await fetch("/chat", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                question: question
            })

        });


        const data = await response.json();


        removeLoading();


        if (!response.ok) {

            throw new Error(data.answer || "Unable to process your request.");

        }


        // Display Gemini answer

        addMessage(
            data.answer || "Sorry, I couldn't generate an answer.",
            "bot"
        );


        // Display matching products

        displayProducts(data.products || []);


    } catch (error) {

        removeLoading();

        console.error("CHAT ERROR:", error);

        addMessage(
            "Sorry, something went wrong. Please try again.",
            "bot"
        );

    } finally {

        sendButton.disabled = false;

        userInput.disabled = false;

        userInput.focus();

    }

}


// =====================================
// SEND MESSAGE USING ENTER KEY
// =====================================

userInput.addEventListener("keydown", function(event) {

    if (event.key === "Enter") {

        event.preventDefault();

        sendMessage();

    }

});
