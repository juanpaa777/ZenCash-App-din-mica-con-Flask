import requests
import spotipy
from spotipy.oauth2 import SpotifyOAuth
import os
from datetime import datetime

class StreamingService:
    def __init__(self):
        self.client_id = os.getenv('SPOTIFY_CLIENT_ID')
        self.client_secret = os.getenv('SPOTIFY_CLIENT_SECRET')
        self.redirect_uri = os.getenv('SPOTIFY_REDIRECT_URI', 'http://localhost:5000/callback/spotify')
        
    def get_focus_playlist(self, mood='focus'):
        """Obtener playlist para atmósfera de enfoque"""
        if not all([self.client_id, self.client_secret]):
            return None
            
        try:
            # Usar playlists públicas sin necesidad de autenticación del usuario
            sp = spotipy.Spotify(
                client_credentials_manager=spotipy.SpotifyClientCredentials(
                    client_id=self.client_id,
                    client_secret=self.client_secret
                )
            )
            
            # Buscar playlists públicas basadas en el mood
            search_queries = {
                'focus': 'focus study deep work',
                'lofi': 'lofi beats chill study',
                'productivity': 'productivity morning energy'
            }
            
            query = search_queries.get(mood, search_queries['focus'])
            results = sp.search(q=query, type='playlist', limit=5)
            
            if results and results.get('playlists') and results['playlists'].get('items'):
                # Filtrar elementos nulos y tomar el primero válido
                valid_playlists = [p for p in results['playlists']['items'] if p is not None]
                
                if valid_playlists:
                    playlist = valid_playlists[0]  # Tomar la primera playlist válida
                    
                    return {
                        'name': playlist['name'],
                        'url': playlist['external_urls']['spotify'],
                        'tracks': playlist.get('tracks', {}).get('total', 0),
                        'image': playlist['images'][0]['url'] if playlist.get('images') else None,
                        'description': playlist['description'][:100] + '...' if playlist.get('description') else None
                    }
                else:
                    return None
            else:
                return None
                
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
