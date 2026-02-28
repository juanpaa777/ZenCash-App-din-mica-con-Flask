# ZenCash AI - Dashboard Financiero Inteligente

Una plataforma tipo Dashboard que centraliza tus finanzas mediante lenguaje natural. En lugar de llenar formularios aburridos, usa un chat para registrar todo.

## 🚀 Características Principales

### 🧠 IA (Cerebro) - Gemini API
Actúa como el "Administrador Pro". Procesa tu frase, extrae el monto y la categoría, y lo guarda en tu base de datos automáticamente.

### 🎵 Streaming - Spotify API
Crea una "Atmósfera de Enfoque". Al abrir tu balance mensual, la app reproduce una playlist de Lo-fi o Focus para que revisar tus gastos no sea estresante.

### 📰 Plataforma Online - NewsAPI & Fixer.io
- **NewsAPI**: Muestra noticias sobre educación financiera o cripto
- **Fixer.io**: Convierte tus gastos a otras monedas si viajas o compras fuera

## 🛠️ Quick Setup

### 1. Clonar el repositorio
```bash
git clone https://github.com/juanpaa777/ZenCash-App-din-mica-con-Flask.git
cd ZenCash-App-din-mica-con-Flask
```

### 2. Crear entorno virtual
```bash
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

### 3. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 4. Configurar Base de Datos MySQL
Ejecuta el schema SQL en tu cliente MySQL:
```bash
mysql -u root -p123456 < schema.sql
```

### 5. Configurar API Keys
Edita el archivo `.env` y configura tus API keys:
```env
GEMINI_API_KEY=tu_gemini_api_key
SPOTIFY_CLIENT_ID=tu_spotify_client_id
SPOTIFY_CLIENT_SECRET=tu_spotify_client_secret
NEWS_API_KEY=tu_news_api_key
FIXER_API_KEY=tu_fixer_api_key
```

### 6. Ejecutar aplicación
```bash
python app.py
```

Visita `http://localhost:5000`

## 📊 Uso del Chat

Ejemplos de comandos:
- "Gasté $25 en comida hoy"
- "Recibí mi salario de $3000"
- "Compré ropa por $150"
- "Gané $500 en freelance"

## 🎵 Playlists Disponibles
- **Focus**: Para concentración profunda
- **Lo-fi**: Relajamiento suave
- **Productivity**: Energía para trabajar

## 💱 Monedas Soportadas
USD, EUR, GBP, JPY, CAD, AUD, CHF, CNY, MXN, ARS, COP, CLP

## 🏗️ Arquitectura

- **Backend**: Flask con MySQL
- **IA**: Google Gemini API
- **Streaming**: Spotify Web API
- **Noticias**: NewsAPI
- **Monedas**: Fixer.io
- **Frontend**: HTML5, CSS3, JavaScript Vanilla

## 📝 Estructura del Proyecto

```
├── app.py              # Aplicación principal Flask
├── services.py         # Servicios externos (Spotify, News, etc.)
├── schema.sql          # Estructura de la base de datos
├── requirements.txt    # Dependencias Python
├── .env               # Variables de entorno (no subir a git)
├── .gitignore         # Archivos ignorados por git
├── templates/         # Plantillas HTML
└── static/           # Archivos estáticos (CSS, JS, imágenes)
```

## 🔧 Configuración de API Keys

### Google Gemini API
1. Ve a [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Crea una nueva API key

### Spotify API
1. Ve a [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)
2. Crea una nueva app
3. Configura Redirect URI: `http://localhost:5000/callback/spotify`

### NewsAPI
1. Regístrate en [NewsAPI.org](https://newsapi.org/)

### Fixer.io
1. Regístrate en [Fixer.io](https://fixer.io/)

## 📄 Licencia

MIT License - ver archivo LICENSE para detalles

## 🤝 Contribuciones

¡Contribuciones son bienvenidas! Por favor abre un issue o submit un pull request.

---

**Desarrollado con ❤️ para hacer las finanzas personales más inteligentes y menos estresantes**
