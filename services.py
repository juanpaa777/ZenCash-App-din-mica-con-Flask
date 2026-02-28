import requests
import spotipy
from spotipy.oauth2 import SpotifyOAuth
import os
from datetime import datetime

class StreamingService:
    def __init__(self):
        self.client_id = os.getenv('SPOTIFY_CLIENT_ID')
        self.client_secret = os.getenv('SPOTIFY_CLIENT_SECRET')
        self.redirect_uri = os.getenv('SPOTIFY_REDIRECT_URI')
        
    def get_focus_playlist(self, mood='focus'):
        """Obtener playlist para atmósfera de enfoque"""
        if not all([self.client_id, self.client_secret]):
            return None
            
        try:
            sp = spotipy.Spotify(
                auth_manager=SpotifyOAuth(
                    client_id=self.client_id,
                    client_secret=self.client_secret,
                    redirect_uri=self.redirect_uri,
                    scope="user-read-playback-state user-modify-playback-state"
                )
            )
            
            # Playlists predefinidas para diferentes estados de ánimo
            playlists = {
                'focus': '37i9dQZF1DX4OzrY981I1s',  # Focus Flow
                'lofi': '37i9dQZF1DX4sWSpwq3LiO',   # Lofi Beats
                'productivity': '37i9dQZF1DX8Uebhn9wzrS'  # Productivity Morning
            }
            
            playlist_id = playlists.get(mood, playlists['focus'])
            playlist = sp.playlist(playlist_id)
            
            return {
                'name': playlist['name'],
                'url': playlist['external_urls']['spotify'],
                'tracks': len(playlist['tracks']['items']),
                'image': playlist['images'][0]['url'] if playlist['images'] else None
            }
        except Exception as e:
            print(f"Error en Spotify: {e}")
            return None

class NewsService:
    def __init__(self):
        self.api_key = os.getenv('NEWS_API_KEY')
        self.base_url = 'https://newsapi.org/v2'
        
    def get_financial_news(self, country='us', category='business'):
        """Obtener noticias sobre educación financiera o cripto"""
        if not self.api_key:
            return []
            
        try:
            url = f"{self.base_url}/top-headlines"
            params = {
                'country': country,
                'category': category,
                'apiKey': self.api_key,
                'pageSize': 5
            }
            
            response = requests.get(url, params=params)
            if response.status_code == 200:
                articles = response.json().get('articles', [])
                return [{
                    'title': article['title'],
                    'description': article['description'],
                    'url': article['url'],
                    'source': article['source']['name'],
                    'publishedAt': article['publishedAt']
                } for article in articles if article['title'] != '[Removed]']
        except Exception as e:
            print(f"Error en NewsAPI: {e}")
            
        return []
    
    def get_crypto_news(self):
        """Obtener noticias específicas de criptomonedas"""
        if not self.api_key:
            return []
            
        try:
            url = f"{self.base_url}/everything"
            params = {
                'q': 'cryptocurrency OR bitcoin OR ethereum OR crypto',
                'sortBy': 'publishedAt',
                'apiKey': self.api_key,
                'pageSize': 3
            }
            
            response = requests.get(url, params=params)
            if response.status_code == 200:
                articles = response.json().get('articles', [])
                return [{
                    'title': article['title'],
                    'description': article['description'],
                    'url': article['url'],
                    'source': article['source']['name'],
                    'publishedAt': article['publishedAt']
                } for article in articles if article['title'] != '[Removed]']
        except Exception as e:
            print(f"Error en NewsAPI (crypto): {e}")
            
        return []

class CurrencyService:
    def __init__(self):
        self.api_key = os.getenv('FIXER_API_KEY')
        self.base_url = 'http://data.fixer.io/api'
        
    def convert_currency(self, from_currency='USD', to_currency='EUR', amount=1):
        """Convertir monedas usando Fixer.io"""
        if not self.api_key:
            return None
            
        try:
            url = f"{self.base_url}/latest"
            params = {
                'access_key': self.api_key,
                'base': from_currency,
                'symbols': to_currency
            }
            
            response = requests.get(url, params=params)
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    rate = data['rates'][to_currency]
                    converted_amount = amount * rate
                    return {
                        'from': from_currency,
                        'to': to_currency,
                        'amount': amount,
                        'converted_amount': round(converted_amount, 2),
                        'rate': rate,
                        'date': data['date']
                    }
        except Exception as e:
            print(f"Error en Fixer.io: {e}")
            
        return None
    
    def get_supported_currencies(self):
        """Obtener lista de monedas soportadas"""
        # Lista de monedas comunes soportadas por Fixer.io
        return {
            'USD': 'Dólar Estadounidense',
            'EUR': 'Euro',
            'GBP': 'Libra Esterlina',
            'JPY': 'Yen Japonés',
            'CAD': 'Dólar Canadiense',
            'AUD': 'Dólar Australiano',
            'CHF': 'Franco Suizo',
            'CNY': 'Yuan Chino',
            'MXN': 'Peso Mexicano',
            'ARS': 'Peso Argentino',
            'COP': 'Peso Colombiano',
            'CLP': 'Peso Chileno'
        }

class MusicSessionService:
    def __init__(self, db_connection):
        self.db = db_connection
        
    def create_music_session(self, playlist_type, playlist_url=None):
        """Crear una sesión de música"""
        try:
            cursor = self.db.cursor()
            query = """
                INSERT INTO music_sessions (session_date, playlist_type, playlist_url)
                VALUES (%s, %s, %s)
            """
            cursor.execute(query, (datetime.now().date(), playlist_type, playlist_url))
            self.db.commit()
            return cursor.lastrowid
        except Exception as e:
            print(f"Error creando sesión de música: {e}")
            return None
    
    def get_today_session(self):
        """Obtener la sesión de música de hoy"""
        try:
            cursor = self.db.cursor(dictionary=True)
            query = """
                SELECT * FROM music_sessions 
                WHERE session_date = CURDATE()
                ORDER BY created_at DESC
                LIMIT 1
            """
            cursor.execute(query)
            return cursor.fetchone()
        except Exception as e:
            print(f"Error obteniendo sesión de música: {e}")
            return None
