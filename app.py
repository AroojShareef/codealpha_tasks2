from flask import Flask, jsonify, render_template, request

from chatbot import FAQChatbot

app = Flask(__name__)
bot = FAQChatbot()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/get_answer", methods=["POST"])
def get_answer():
    data = request.get_json(silent=True) or {}
    user_question = data.get("question", "")
    result = bot.get_answer(user_question)
    return jsonify(result)


@app.route("/domains")
def domains():
    """Returns each domain with a few example questions, for the sidebar."""
    return jsonify(bot.domains_summary())


if __name__ == "__main__":
    app.run(debug=True)
