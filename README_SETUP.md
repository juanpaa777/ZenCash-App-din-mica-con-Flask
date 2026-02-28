# ZenCash AI - Configuración Completa

## 🚀 Pasos para Configurar tu Aplicación

### 1. Configurar Base de Datos MySQL

```sql
-- Copia y pega este código en tu cliente MySQL (MySQL Workbench, phpMyAdmin, etc.)

CREATE DATABASE IF NOT EXISTS zencash_ai CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE zencash_ai;

CREATE TABLE IF NOT EXISTS transactions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    type ENUM('income', 'expense') NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    category VARCHAR(50) NOT NULL,
    description TEXT NOT NULL,
    date DATE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_date (date),
    INDEX idx_type (type),
    INDEX idx_category (category)
);

CREATE TABLE IF NOT EXISTS user_settings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    setting_key VARCHAR(100) NOT NULL UNIQUE,
    setting_value TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS music_sessions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    session_date DATE NOT NULL,
    playlist_type VARCHAR(50) NOT NULL,
    playlist_url VARCHAR(500),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_session_date (session_date)
);

INSERT INTO user_settings (setting_key, setting_value) VALUES 
('default_currency', 'USD'),
('focus_music_enabled', 'true'),
('news_enabled', 'true'),
('monthly_budget', '2000.00')
ON DUPLICATE KEY UPDATE setting_value = VALUES(setting_value);
```

### 2. Instalar Dependencias

```bash
pip install -r requirements.txt
```

### 3. Configurar API Keys

Edita el archivo `.env` y reemplaza los valores placeholder:

```env
# Configuración de Base de Datos MySQL (ya configurada por defecto)
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=123456
DB_NAME=zencash_ai

# AI (Cerebro) - Google Gemini API
GEMINI_API_KEY=tu_gemini_api_key_aqui

# Streaming - Spotify API
SPOTIFY_CLIENT_ID=tu_spotify_client_id_aqui
SPOTIFY_CLIENT_SECRET=tu_spotify_client_secret_aqui
SPOTIFY_REDIRECT_URI=http://localhost:5000/callback/spotify

# Plataforma Online - NewsAPI (noticias financieras)
NEWS_API_KEY=tu_news_api_key_aqui

# Plataforma Online - Fixer.io (conversión de monedas)
FIXER_API_KEY=tu_fixer_api_key_aqui
```

### 4. Obtener API Keys

#### Google Gemini API
1. Ve a [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Crea una nueva API key
3. Copia y pega en `GEMINI_API_KEY`

#### Spotify API
1. Ve a [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)
2. Crea una nueva app
3. Obtén `Client ID` y `Client Secret`
4. Configura `Redirect URI` como `http://localhost:5000/callback/spotify`

#### NewsAPI
1. Ve a [NewsAPI.org](https://newsapi.org/)
2. Regístrate y obtén tu API key gratuita
3. Copia y pega en `NEWS_API_KEY`

#### Fixer.io
1. Ve a [Fixer.io](https://fixer.io/)
2. Regístrate y obtén tu API key gratuita
3. Copia y pega en `FIXER_API_KEY`

### 5. Ejecutar la Aplicación

```bash
python app.py
```

La aplicación estará disponible en `http://localhost:5000`

## 🎵 Nuevas Funcionalidades Integradas

### Streaming (Spotify)
- **Endpoint**: `/api/music/focus?mood=focus`
- **Tipos de mood**: `focus`, `lofi`, `productivity`
- **Función**: Crea playlists automáticas para atmósfera de enfoque

### Noticias Financieras
- **Endpoint**: `/api/news/financial`
- **Función**: Muestra noticias de negocios y criptomonedas

### Conversión de Monedas
- **Endpoint**: `/api/currency/convert?from=USD&to=EUR&amount=100`
- **Endpoint monedas**: `/api/currencies`
- **Función**: Convierte entre diferentes monedas

## 📊 Estructura de Datos

### Transacciones
- **type**: 'income' o 'expense'
- **amount**: Valor numérico con decimales
- **category**: Categoría predefinida
- **description**: Descripción libre
- **date**: Fecha de la transacción

### Categorías Disponibles
**Gastos**: Comida, Transporte, Renta, Entretenimiento, Salud, Educación, Ropa, Servicios, Otros
**Ingresos**: Salario, Freelance, Inversiones, Regalo, Otros

## 🔧 Configuración Adicional

La aplicación incluye configuración para:
- Moneda por defecto
- Música de enfoque activada/desactivada
- Noticias activadas/desactivadas
- Presupuesto mensual

## 🚀 Uso del Chat

Ejemplos de comandos que puedes usar en el chat:
- "Gasté $25 en comida hoy"
- "Recibí mi salario de $3000"
- "Compré ropa por $150"
- "Gané $500 en freelance"

La IA detectará automáticamente las transacciones y las guardará en la base de datos.
