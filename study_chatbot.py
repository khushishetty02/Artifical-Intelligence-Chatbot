"""StudyBuddy: a friendly offline chatbot. No API key needed.
Run:  python study_chatbot.py          (chat window)
      python study_chatbot.py --text   (terminal chat)
"""
import difflib
import random
import re
import sys

# Knowledge base: add a new subject by copying one block
TOPICS = {
    "python": {
        "about": "Python is an easy-to-read, high-level language created by Guido van Rossum and released in 1991.",
        "uses": "Web development, data science, AI, automation and scripting.",
        "features": "Simple syntax, dynamic typing, automatic memory management, many libraries.",
        "example": 'name = "Friend"\nprint(f"Hello, {name}!")',
    },
    "r": {
        "about": "R is a language for statistics and data analysis, created by Ross Ihaka and Robert Gentleman.",
        "uses": "Statistics, data visualisation, research and bioinformatics.",
        "features": "Vector operations, data frames, strong plotting (ggplot2), many CRAN packages.",
        "example": 'marks <- c(80, 90, 70)\nprint(mean(marks))',
    },
    "c": {
        "about": "C is a compiled, procedural language developed by Dennis Ritchie at Bell Labs in the early 1970s.",
        "uses": "Operating systems, embedded devices, compilers and drivers.",
        "features": "Fast, pointers, manual memory management, portable.",
        "example": '#include <stdio.h>\nint main(void) {\n    printf("Hello, World!\\n");\n    return 0;\n}',
    },
    "java": {
        "about": "Java is an object-oriented language from Sun Microsystems, released in 1995.",
        "uses": "Android apps, banking and enterprise systems, web back ends.",
        "features": "Runs on the JVM, object-oriented, garbage collection, strong typing.",
        "example": 'public class Main {\n    public static void main(String[] args) {\n        System.out.println("Hello, World!");\n    }\n}',
    },
    "ai": {
        "about": "Artificial Intelligence (AI) is about making computers do tasks that usually need human intelligence.",
        "uses": "Chatbots, recommendations, image recognition, translation, self-driving cars.",
        "features": "Main areas: machine learning, deep learning, language processing, computer vision.",
        "example": '# A tiny rule-based AI\nmarks = 75\nprint("Pass" if marks >= 40 else "Try again")',
    },
    "machine learning": {
        "about": "Machine learning is a part of AI where computers learn patterns from data.",
        "uses": "Spam filters, price prediction, recommendations, fraud detection.",
        "features": "Types: supervised, unsupervised and reinforcement learning.",
        "example": 'from sklearn.linear_model import LinearRegression\nm = LinearRegression().fit([[1], [2], [3]], [2, 4, 6])\nprint(m.predict([[4]]))',
    },
    "sql": {
        "about": "SQL is the standard language for working with relational databases.",
        "uses": "Storing, searching and updating data in apps and reports.",
        "features": "SELECT, INSERT, UPDATE, DELETE, joins and grouping.",
        "example": "SELECT name, marks FROM students WHERE marks > 50;",
    },
    "html": {
        "about": "HTML is the markup language that gives web pages their structure.",
        "uses": "Building websites, together with CSS and JavaScript.",
        "features": "Tags, links, images, forms and tables.",
        "example": "<h1>Hello!</h1>\n<p>My first web page.</p>",
    },
}

ALIASES = {"py": "python", "artificial intelligence": "ai", "ml": "machine learning"}

INTENTS = {
    "example": ["example", "code", "program", "syntax"],
    "uses": ["use", "uses", "used", "application", "applications", "why"],
    "features": ["feature", "features", "advantage", "advantages", "types"],
    "about": ["what", "about", "explain", "tell", "define"],
}


class StudyBuddy:
    def __init__(self):
        self.topic = None  # remembered for follow-up questions

    def find_topic(self, text, words):
        for alias, real in ALIASES.items():
            if re.search(rf"\b{alias}\b", text):
                return real
        for topic in TOPICS:
            if re.search(rf"\b{topic}\b(?![+#])", text):
                return topic
        # small spelling mistakes, e.g. "pyton"
        for word in words:
            if len(word) > 3:
                match = difflib.get_close_matches(word, TOPICS, n=1, cutoff=0.8)
                if match:
                    return match[0]
        return None

    def reply(self, message):
        text = message.lower().strip()
        words = re.findall(r"[a-z+#]+", text)
        topic = self.find_topic(text, words)
        intent = next((name for name, keys in INTENTS.items()
                       if any(k in words for k in keys)), None)

        if not topic:
            if set(words) & {"hi", "hello", "hey", "namaste"}:
                return random.choice(["Hello! 😊 What shall we learn today?",
                                      "Hi there! Ask me about any subject."])
            if "thank" in text:
                return "You're welcome! Happy learning 🌟"
            if set(words) & {"bye", "exit", "quit"}:
                return "Bye! Come back soon 👋"
            if "help" in words or "topics" in words:
                return "I know: " + ", ".join(TOPICS) + ".\nTry: 'What is Java?' then 'example'."
            if "c++" in words or "c#" in words:
                return "I haven't learned that one yet. Type 'topics' to see what I know."
            if intent and intent != "about" and self.topic:
                topic = self.topic
            else:
                return "Sorry, I don't know that yet 🙂 Type 'topics' to see what I know."

        self.topic = topic
        intent = intent or "about"
        title = topic.upper() if len(topic) <= 3 else topic.title()
        opener = random.choice(["Great question!", "Sure thing!", "Happy to help!"])
        return (f"{opener} {title} - {intent}:\n{TOPICS[topic][intent]}\n\n"
                "You can also ask for: example, uses or features.")


WELCOME = "Hi! I'm StudyBuddy 🤖 Ask me about Python, R, C, Java, AI and more. Type 'topics' for the list."


def run_text():
    bot = StudyBuddy()
    print("Bot:", WELCOME)
    while True:
        msg = input("You: ")
        print("Bot:", bot.reply(msg))
        if msg.lower().strip() in ("bye", "exit", "quit"):
            break


def run_window():
    import tkinter as tk
    from tkinter import scrolledtext

    bot = StudyBuddy()
    root = tk.Tk()
    root.title("StudyBuddy Chatbot")
    root.geometry("600x500")
    chat = scrolledtext.ScrolledText(root, wrap="word", font=("Arial", 11), state="disabled")

    def show(who, text):
        chat.config(state="normal")
        chat.insert("end", f"{who}: {text}\n\n")
        chat.config(state="disabled")
        chat.see("end")

    def send(event=None):
        msg = entry.get().strip()
        if msg:
            entry.delete(0, "end")
            show("You", msg)
            show("Bot", bot.reply(msg))

    bottom = tk.Frame(root)
    bottom.pack(side="bottom", fill="x", padx=8, pady=8)
    entry = tk.Entry(bottom, font=("Arial", 12))
    entry.pack(side="left", fill="x", expand=True)
    entry.bind("<Return>", send)
    tk.Button(bottom, text="Send", command=send).pack(side="right", padx=(8, 0))
    chat.pack(fill="both", expand=True, padx=8, pady=(8, 0))
    show("Bot", WELCOME)
    entry.focus()
    root.mainloop()


if __name__ == "__main__":
    run_text() if "--text" in sys.argv else run_window()
