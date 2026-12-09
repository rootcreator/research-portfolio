import os
import dj_database_url
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
SECRET_KEY = 'django-insecure-1zi%&irc634^mn%lu9*el4w4%xs+nfq6x)8bt#w^w4=ijbtx%)'
DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'
ALLOWED_HOSTS = os.getenv('ALLOWED_HOSTS', 'localhost,127.0.0.1,.vercel.app,ecomos-y1xs.onrender.com').split(',')

INSTALLED_APPS = [
    'daphne',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'corsheaders',
    'channels',
    'apps.agents',
    'apps.treasury',
    'apps.observability',
    'apps.governance',
    'apps.memory',
    'apps.analytics',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'
ASGI_APPLICATION = 'config.asgi.application'

DATABASES = {
    'default': dj_database_url.config(
        default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}",
        conn_max_age=0,
        conn_health_checks=True,
    )
}

# Add timeouts for more stable migrations
DATABASES['default']['OPTIONS'] = {
    'connect_timeout': 10,
    'options': '-c statement_timeout=60000', # 60 seconds
}

REST_FRAMEWORK = {
    'DEFAULT_PERMISSION_CLASSES': ['rest_framework.permissions.AllowAny'],
}

CORS_ALLOW_ALL_ORIGINS = True

# CSRF Trusted Origins for Render and Vercel
CSRF_TRUSTED_ORIGINS = [
    'https://ecomos-y1xs.onrender.com',
    'https://*.vercel.app',
]

# Static Files (Production)
STATIC_URL = '/static/'
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

# --- AgentOS Infrastructure Settings ---
CIRCLE_API_KEY = os.getenv('CIRCLE_API_KEY')
CIRCLE_BASE_URL = os.getenv('CIRCLE_BASE_URL', 'https://api.circle.com')
CIRCLE_ENTITY_SECRET_REF = os.getenv('CIRCLE_ENTITY_SECRET_REF')
CIRCLE_ENTITY_SECRET = os.getenv('CIRCLE_ENTITY_SECRET')
CIRCLE_WALLET_SET_ID = os.getenv('CIRCLE_WALLET_SET_ID')
ALCHEMY_API_KEY = os.getenv('ALCHEMY_API_KEY')
ARC_RPC_URL = os.getenv('ARC_RPC_URL')
ETH_RPC_URL = os.getenv('ETH_RPC_URL')
POLYGON_RPC_URL = os.getenv('POLYGON_RPC_URL')
ALCHEMY_BASE_URL = ARC_RPC_URL if ARC_RPC_URL else f"https://arc-testnet.g.alchemy.com/v2/{ALCHEMY_API_KEY}"

# --- AI & Reasoning ---
GROQ_API_KEY = os.getenv('GROQ_API_KEY')
OPENROUTER_API_KEY = os.getenv('OPENROUTER_API_KEY')
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
HUGGINGFACE_API_TOKEN = os.getenv('HUGGINGFACE_API_TOKEN')
DEFAULT_MODEL = os.getenv('DEFAULT_MODEL', 'llama-3.3-70b-versatile')
EXTRACTION_MODEL = os.getenv('EXTRACTION_MODEL', 'openai/gpt-3.5-turbo')

# --- Memory & Storage ---
MEMORY_MODEL_ID = os.getenv('MEMORY_MODEL_ID', 'all-MiniLM-L6-v2')
MEMORY_VECTOR_DIMENSIONS = 384
MEMORY_SEARCH_LIMIT = 5

# --- Market Data ---
FMP_API_KEY = os.getenv('FMP_API_KEY')
ALPACA_API_KEY = os.getenv('ALPACA_API_KEY')
ALPACA_SECRET_KEY = os.getenv('ALPACA_SECRET_KEY')
POLYGON_API_KEY = os.getenv('POLYGON_API_KEY')
MORALIS_API_KEY = os.getenv('MORALIS_API_KEY')
DUNE_API_KEY = os.getenv('DUNE_API_KEY')
DEBANK_API_KEY = os.getenv('DEBANK_API_KEY')
POLYMARKET_API_KEY = os.getenv('POLYMARKET_API_KEY')

# --- Social & Search APIs ---
RAPIDAPI_KEY = os.getenv('RAPIDAPI_KEY')
TWITTER_BEARER_TOKEN = os.getenv('TWITTER_BEARER_TOKEN')
REDDIT_CLIENT_ID = os.getenv('REDDIT_CLIENT_ID')
REDDIT_CLIENT_SECRET = os.getenv('REDDIT_CLIENT_SECRET')
GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')
GOOGLE_CX = os.getenv('GOOGLE_CX')

# --- Liquidity & Execution ---
LIVE_EXECUTION_MODE = os.getenv('LIVE_EXECUTION_MODE', 'False').lower() == 'true'
ZEROEX_API_KEY = os.getenv('ZEROEX_API_KEY')
LIFI_API_KEY = os.getenv('LIFI_API_KEY')
AAVE_POOL_ADDRESS = os.getenv('AAVE_POOL_ADDRESS')

# --- Agent Wallets ---
AGENT_OPERATOR_PRIVATE_KEY = os.getenv('AGENT_OPERATOR_PRIVATE_KEY')
AGENT_EURC_PRIVATE_KEY = os.getenv('AGENT_EURC_PRIVATE_KEY')
AGENT_FEE_COLLECTOR_PRIVATE_KEY = os.getenv('AGENT_FEE_COLLECTOR_PRIVATE_KEY')

# --- Network Configuration ---
ARC_NETWORK = os.getenv('ARC_NETWORK', 'ARC-TESTNET')
USDC_CONTRACT_ADDRESS = os.getenv('USDC_CONTRACT_ADDRESS')
EURC_CONTRACT_ADDRESS = os.getenv('EURC_CONTRACT_ADDRESS')

# --- Static Files & Defaults ---
STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# --- Channel Layers (WebSockets) ---
CHANNEL_LAYERS = {
    "default": {
        "BACKEND": "channels.layers.InMemoryChannelLayer"
    }
}

# --- Supabase Configuration ---
SUPABASE_URL = os.getenv('SUPABASE_URL', 'https://twyfeuaextvvijqyfttx.supabase.co')
SUPABASE_KEY = os.getenv('SUPABASE_KEY', os.getenv('SUPABASE_SERVICE_ROLE_KEY', ''))


