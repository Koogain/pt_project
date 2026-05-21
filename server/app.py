import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask
from server.routes.auth import auth_bp
from server.routes.medi import medi_bp
from server.routes.records import records_bp

app = Flask(__name__)

app.register_blueprint(auth_bp)
app.register_blueprint(medi_bp)
app.register_blueprint(records_bp)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)