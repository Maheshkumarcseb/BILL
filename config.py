class Config:
    SECRET_KEY = "supersecretkey"
    SQLALCHEMY_DATABASE_URI = "mysql+pymysql://root:tiger@localhost/billing_db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
