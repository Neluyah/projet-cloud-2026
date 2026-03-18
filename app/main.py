from flask import Flask, render_template, jsonify
from app.storage import Storage

app = Flask(__name__)
storage = Storage()

@app.route('/')
def index():
    events = storage.get_events()
    news = storage.get_news()
    faq = storage.get_faq()
    return render_template('index.html', events=events, news=news, faq=faq)

@app.route('/api/events')
def get_events():
    return jsonify({"items": storage.get_events()})

@app.route('/api/news')
def get_news():
    return jsonify({"items": storage.get_news()})

@app.route('/api/faq')
def get_faq():
    return jsonify({"items": storage.get_faq()})

@app.route('/healthz')
def healthz():
    return jsonify({"status": "ok", "message": "Service is healthy"}), 200

@app.route('/readyz')
def readyz():
    is_ready = storage.is_ready()
    status_code = 200 if is_ready else 503
    return jsonify({
        "status": "ready" if is_ready else "not ready",
        "message": "Storage is accessible" if is_ready else "Storage is not accessible"
    }), status_code

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
