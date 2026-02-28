from flask import Flask, render_template, request, jsonify
import mysql.connector
from mysql.connector import Error
import json
import re
from datetime import datetime, timedelta
import google.generativeai as genai
import os
from dotenv import load_dotenv
from services import StreamingService, NewsService, CurrencyService, MusicSessionService

# Cargar variables de entorno
load_dotenv()

app = Flask(__name__)

# Configuración de la base de datos MySQL
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', '123456'),
    'database': os.getenv('DB_NAME', 'zencash_ai')
}

# Inicializar servicios externos
streaming_service = StreamingService()
news_service = NewsService()
currency_service = CurrencyService()

# Configure Gemini AI
genai.configure(api_key=os.getenv('GEMINI_API_KEY', 'AIzaSyBYuE9ZcxJ6qex0MjowXnAUdOjM59Cvcek'))
model = genai.GenerativeModel('gemini-2.0-flash-exp')

def get_db():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        print(f"Error conectando a MySQL: {e}")
        return None

def init_db():
    conn = get_db()
    if conn:
        cursor = conn.cursor()
        # La tabla ya debería estar creada por el schema.sql
        # Solo verificamos la conexión
        cursor.execute("SELECT 1")
        conn.close()
        print("Base de datos MySQL conectada correctamente")

def get_financial_context():
    conn = get_db()
    if not conn:
        return "Error de conexión a la base de datos"
    
    cursor = conn.cursor(dictionary=True)
    
    # Obtener últimas transacciones
    cursor.execute('SELECT * FROM transactions ORDER BY date DESC LIMIT 50')
    transactions = cursor.fetchall()
    
    # Obtener totales
    cursor.execute("SELECT COALESCE(SUM(amount),0) as total FROM transactions WHERE type='income'")
    total_income = cursor.fetchone()['total']
    
    cursor.execute("SELECT COALESCE(SUM(amount),0) as total FROM transactions WHERE type='expense'")
    total_expenses = cursor.fetchone()['total']
    
    conn.close()
    
    tx_list = []
    for t in transactions:
        tx_list.append(f"- {t['date']}: {t['type']} ${t['amount']} ({t['category']}) - {t['description']}")
    
    return f"""
Contexto financiero del usuario:
- Balance actual: ${total_income - total_expenses:.2f}
- Total ingresos: ${total_income:.2f}
- Total gastos: ${total_expenses:.2f}
Últimas transacciones:
{chr(10).join(tx_list) if tx_list else 'Sin transacciones aún'}
"""

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/chat', methods=['POST'])
def chat():
    user_message = request.json.get('message', '')
    
    financial_context = get_financial_context()
    
    prompt = f"""Eres ZenCash AI, un asistente financiero inteligente y amigable. 
    
{financial_context}

El usuario dice: "{user_message}"

Tu tarea:
1. Detecta si el mensaje contiene una transacción financiera (gasto o ingreso).
2. Si contiene una transacción, extráela en formato JSON al inicio de tu respuesta así:
   TRANSACTION_JSON: {{"type": "expense" o "income", "amount": número, "category": "categoría", "description": "descripción"}}
3. Las categorías posibles para gastos: Comida, Transporte, Renta, Entretenimiento, Salud, Educación, Ropa, Servicios, Otros
4. Las categorías posibles para ingresos: Salario, Freelance, Inversiones, Regalo, Otros
5. Responde de forma amigable, breve y útil en español. Da consejos financieros cuando sea apropiado.
6. Si no hay transacción, solo responde normalmente como asistente financiero.

Responde siempre en español."""

    try:
        response = model.generate_content(prompt)
        response_text = response.text
        
        transaction_data = None
        if 'TRANSACTION_JSON:' in response_text:
            try:
                json_match = re.search(r'TRANSACTION_JSON:\s*(\{[^}]+\})', response_text)
                if json_match:
                    transaction_data = json.loads(json_match.group(1))
                    response_text = response_text.replace(json_match.group(0), '').strip()
                    
                    # Save transaction
                    if transaction_data and all(k in transaction_data for k in ['type', 'amount', 'category', 'description']):
                        conn = get_db()
                        if conn:
                            cursor = conn.cursor()
                            cursor.execute(
                                'INSERT INTO transactions (type, amount, category, description, date) VALUES (%s, %s, %s, %s, %s)',
                                (transaction_data['type'], float(transaction_data['amount']), 
                                 transaction_data['category'], transaction_data['description'],
                                 datetime.now().strftime('%Y-%m-%d'))
                            )
                            conn.commit()
                            conn.close()
            except (json.JSONDecodeError, Exception) as e:
                print(f"Error parsing transaction: {e}")
        
        return jsonify({
            'response': response_text,
            'transaction': transaction_data
        })
    except Exception as e:
        return jsonify({'response': f'Error al procesar: {str(e)}', 'transaction': None}), 500

@app.route('/api/transactions')
def get_transactions():
    conn = get_db()
    if not conn:
        return jsonify({'error': 'Error de conexión a la base de datos'}), 500
    
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM transactions ORDER BY created_at DESC')
    transactions = cursor.fetchall()
    conn.close()
    return jsonify(transactions)

@app.route('/api/stats')
def get_stats():
    conn = get_db()
    if not conn:
        return jsonify({'error': 'Error de conexión a la base de datos'}), 500
    
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("SELECT COALESCE(SUM(amount),0) as total FROM transactions WHERE type='income'")
    total_income = cursor.fetchone()['total']
    
    cursor.execute("SELECT COALESCE(SUM(amount),0) as total FROM transactions WHERE type='expense'")
    total_expenses = cursor.fetchone()['total']
    
    # Category breakdown for expenses
    cursor.execute(
        "SELECT category, SUM(amount) as total FROM transactions WHERE type='expense' GROUP BY category"
    )
    expense_categories = cursor.fetchall()
    
    # Last 7 days data
    seven_days = []
    for i in range(6, -1, -1):
        date = (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
        cursor.execute("SELECT COALESCE(SUM(amount),0) as total FROM transactions WHERE type='income' AND date=%s", (date,))
        day_income = cursor.fetchone()['total']
        
        cursor.execute("SELECT COALESCE(SUM(amount),0) as total FROM transactions WHERE type='expense' AND date=%s", (date,))
        day_expense = cursor.fetchone()['total']
        
        seven_days.append({'date': date, 'income': day_income, 'expense': day_expense})
    
    conn.close()
    
    return jsonify({
        'total_income': float(total_income),
        'total_expenses': float(total_expenses),
        'balance': float(total_income - total_expenses),
        'expense_categories': [{'category': c['category'], 'total': float(c['total'])} for c in expense_categories],
        'seven_days': seven_days
    })

@app.route('/api/transactions/<int:tx_id>', methods=['DELETE'])
def delete_transaction(tx_id):
    conn = get_db()
    if not conn:
        return jsonify({'error': 'Error de conexión a la base de datos'}), 500
    
    cursor = conn.cursor()
    cursor.execute('DELETE FROM transactions WHERE id=%s', (tx_id,))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/api/music/focus')
def get_focus_music():
    """Obtener playlist de enfoque"""
    mood = request.args.get('mood', 'focus')
    playlist = streaming_service.get_focus_playlist(mood)
    
    # Crear sesión de música si hay playlist
    if playlist:
        conn = get_db()
        if conn:
            music_service = MusicSessionService(conn)
            music_service.create_music_session(mood, playlist['url'])
            conn.close()
    
    return jsonify(playlist or {'error': 'Servicio de música no configurado'})

@app.route('/api/news/financial')
def get_financial_news():
    """Obtener noticias financieras"""
    business_news = news_service.get_financial_news()
    crypto_news = news_service.get_crypto_news()
    
    return jsonify({
        'business_news': business_news,
        'crypto_news': crypto_news
    })

@app.route('/api/currency/convert')
def convert_currency():
    """Convertir monedas"""
    from_currency = request.args.get('from', 'USD')
    to_currency = request.args.get('to', 'EUR')
    amount = float(request.args.get('amount', 1))
    
    result = currency_service.convert_currency(from_currency, to_currency, amount)
    return jsonify(result or {'error': 'Servicio de conversión no configurado'})

@app.route('/api/currencies')
def get_supported_currencies():
    """Obtener monedas soportadas"""
    return jsonify(currency_service.get_supported_currencies())

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)
