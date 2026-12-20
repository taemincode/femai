const form = document.querySelector('#chat-form');
const input = document.querySelector('#user-input');
const chatBox = document.querySelector('#chat-box');
const chatbot = document.getElementById("chatbot");
const heading = document.querySelector('#chat-box h1');
const greeting = document.getElementById('greeting');


const fullDay = new Date().toLocaleDateString('en-US', { weekday: 'long' });
const dayBasedGreeting =
    fullDay == "Monday" ? "Fresh start to the week!" :
    fullDay == "Tuesday" ? "Keep going, you're doing great!" :
    fullDay == "Wednesday" ? "Halfway through the week!" :
    fullDay == "Thursday" ? "Almost there, keep pushing!" :
    fullDay == "Friday" ? "Happy Friday!!!":
    fullDay == "Saturday" ? "Saturdays are always nice!" :
    fullDay == "Sunday" ? "Enjoy your Sunday!" : "";

const greetings = [
    "I know a lot about FEM...",
    "Ready when you are",
    "What do you wanna know?",
    "Femai = FEM + AI",
    "Go Wolves! Go Wolves!",
    dayBasedGreeting
];

const randomIndex = Math.floor(Math.random() * greetings.length);
greeting.textContent = greetings[randomIndex];
requestAnimationFrame(() => greeting.classList.add("show"));

form.addEventListener('submit', function(event) {
    event.preventDefault();

    const userMessage = input.value.trim();

    if (userMessage === '') {
        return;
    }

    const isFirstMessage = !chatBox.querySelector('.message.user');

    if (isFirstMessage) {
        chatbot.classList.remove("empty");
        greeting.remove();
    }

    const userElement = addMessage(userMessage, 'user');
    input.value = '';

    const thinkingMessage = addMessage('Let me think a bit...', 'bot');

    if (!isFirstMessage) {
        const topGap = 24;
        const viewportHeight = document.documentElement.clientHeight;

        const offset = userElement.getBoundingClientRect().top
                    - chatBox.getBoundingClientRect().top;

        const minHeight = offset + viewportHeight - topGap;

        chatBox.style.minHeight = `${minHeight}px`;

        const spaceBelow = document.scrollingElement.scrollHeight
                        - chatBox.getBoundingClientRect().bottom
                        - window.scrollY;

        chatBox.style.minHeight = `${Math.max(0, minHeight - spaceBelow)}px`;

        window.scrollTo({
            top: userElement.getBoundingClientRect().top
                + window.scrollY - topGap,
            behavior: 'smooth'
        });
    }

    fetch('/chat', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            message: userMessage,
        })
    })
    .then(response => response.json())
    .then(data => {
        const cleanText = data.response.replace(/[\u00A0\u202F]/g, ' ');
        typeMessage(cleanText, thinkingMessage);
    })
    .catch(error => {
        console.error(error);
        thinkingMessage.textContent = 'Sorry, something went wrong.';
    });
});

function addMessage(text, sender) {
    const message = document.createElement('div');
    message.classList.add('message', sender);
    message.textContent = text;

    chatBox.appendChild(message);

    return message;
}

function typeMessage(text, messageElement) {
    messageElement.innerHTML = marked.parse(text);

    messageElement.classList.remove('fade-in');
    void messageElement.offsetWidth;
    messageElement.classList.add('fade-in');
}