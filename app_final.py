from flask import Flask, request, jsonify, session
from flask_cors import CORS
from pymongo import MongoClient
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os
import uuid
from bson import ObjectId

load_dotenv()

app = Flask(__name__)
CORS(app, supports_credentials=True, origins=["https://audiostudio-site.vercel.app"])
app.secret_key = os.getenv('SECRET_KEY', 'chave-super-secreta')

# MongoDB
uri = os.getenv("MONGODB_URI")
db_name = os.getenv("DB_NAME")

try:
    client = MongoClient(uri)
    db = client[db_name]
    users = db["users"]
    songs = db["songs"]
    print("✅ Conectado ao MongoDB")
except Exception as e:
    print(f"❌ Erro no MongoDB: {e}")
    raise e

# ============================================
# ROTA DE SAÚDE
# ============================================
@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "ok"})

# ============================================
# ROTAS DE AUTENTICAÇÃO
# ============================================
@app.route('/register', methods=['POST'])
def register():
    try:
        data = request.json
        if not data:
            return jsonify({'error': 'Dados não fornecidos'}), 400
            
        email = data.get('email', '').lower().strip()
        password = data.get('password', '')
        name = data.get('name', 'Usuário')
        
        if not email or not password:
            return jsonify({'error': 'Email e senha obrigatórios'}), 400
        
        if users.find_one({'email': email}):
            return jsonify({'error': 'Email já cadastrado'}), 400
        
        user = {
            'email': email,
            'name': name,
            'password_hash': generate_password_hash(password),
            'created_at': datetime.utcnow(),
            'plan': 'free',
            'monthly_usage': 0
        }
        
        result = users.insert_one(user)
        return jsonify({'success': True, 'user': {'id': str(result.inserted_id), 'email': email, 'name': name}}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/login', methods=['POST'])
def login():
    try:
        data = request.json
        if not data:
            return jsonify({'error': 'Dados não fornecidos'}), 400
            
        email = data.get('email', '').lower().strip()
        password = data.get('password', '')
        
        if not email or not password:
            return jsonify({'error': 'Email e senha obrigatórios'}), 400
        
        user = users.find_one({'email': email})
        if not user or not check_password_hash(user['password_hash'], password):
            return jsonify({'error': 'Email ou senha inválidos'}), 401
        
        return jsonify({'success': True, 'user': {'id': str(user['_id']), 'email': user['email'], 'name': user.get('name', '')}})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/me', methods=['GET'])
def me():
    return jsonify({'message': 'API funcionando'}), 200

if __name__ == '__main__':
    app.run(debug=True, port=5000)
