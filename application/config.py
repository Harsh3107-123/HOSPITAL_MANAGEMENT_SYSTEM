class config:
    DEBUG=False
    SQLALCHEMY_TRACK_MODIFICATIONS=True
    
class local_development_config(config):
    DEBUG=True
    SQLALCHEMY_DATABASE_URI="sqlite:///hospital_management.db"
    SECRET_KEY="This is a secret key"
    SECURITY_PASSWORD_HASH="argon2"
    SECURITY_PASSWORD_SALT="this is a salt" 
    WTF_CSRF_ENABLED=False
    SECURITY_TOKEN_AUTHENTICATION_HEADER="Authentication-token"
    CACHE_TYPE = "RedisCache"
    CACHE_REDIS_HOST = "localhost"