#!/usr/bin/env python3
"""
Test del servicio de NewsAPI
"""
import sys
import os
from dotenv import load_dotenv
from services import NewsService

# Cargar variables de entorno
load_dotenv()

def test_news_service():
    """Probar servicio de noticias"""
    print("📰 Test: Servicio de Noticias - ZenCash AI")
    print("=" * 50)
    
    try:
        news_service = NewsService()
        
        # Verificar API key
        api_key = news_service.api_key
        print(f"API Key: {api_key[:10]}...{api_key[-10:] if api_key else 'None'}")
        
        if not api_key:
            print("❌ API Key de NewsAPI no configurada")
            print("💡 Configura NEWS_API_KEY en .env")
            print("\n📖 Pasos para obtener API Key:")
            print("1. Ve a https://newsapi.org/")
            print("2. Haz clic en 'Get API Key'")
            print("3. Regístrate y verifica tu email")
            print("4. Copia tu API Key y agrégala a .env")
            return False
        
        # Probar noticias financieras
        print("\nProbando noticias financieras...")
        business_news = news_service.get_financial_news()
        
        if business_news:
            print(f"✅ Noticias de negocio: {len(business_news)} artículos")
            for i, news in enumerate(business_news[:2], 1):
                print(f"   {i}. {news.get('title', 'N/A')[:50]}...")
                print(f"      Fuente: {news.get('source', 'N/A')}")
        else:
            print("❌ No se pudieron obtener noticias de negocio")
        
        # Probar noticias de crypto
        print("\nProbando noticias de criptomonedas...")
        crypto_news = news_service.get_crypto_news()
        
        if crypto_news:
            print(f"✅ Noticias de crypto: {len(crypto_news)} artículos")
            for i, news in enumerate(crypto_news[:2], 1):
                print(f"   {i}. {news.get('title', 'N/A')[:50]}...")
                print(f"      Fuente: {news.get('source', 'N/A')}")
        else:
            print("❌ No se pudieron obtener noticias de crypto")
        
        if business_news or crypto_news:
            print(f"\n✅ NewsAPI funciona correctamente")
            return True
        else:
            print(f"\n❌ NewsAPI no funciona")
            return False
            
    except Exception as e:
        print(f"❌ ERROR en NewsAPI: {str(e)[:200]}...")
        return False

if __name__ == "__main__":
    print("TEST DE NEWSAPI - ZenCash AI")
    print("=" * 50)
    
    if test_news_service():
        print("\n" + "=" * 50)
        print("🎉 NEWSAPI FUNCIONA PERFECTAMENTE")
        print("✅ Listo para usar en ZenCash AI")
        print("\n📱 Endpoints disponibles:")
        print("   GET /api/news/financial - Noticias financieras")
        sys.exit(0)
    else:
        print("\n" + "=" * 50)
        print("❌ ERROR EN NEWSAPI")
        print("💡 Revisa tu API key en .env")
        sys.exit(1)
