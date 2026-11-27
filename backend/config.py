import os

SMTP_HOST = os.environ.get('SMTP_HOST', 'smtp.gmail.com')
SMTP_PORT = int(os.environ.get('SMTP_PORT', 587))
SMTP_USER = os.environ.get('SMTP_USER', '')
SMTP_PASS = os.environ.get('SMTP_PASS', '')
SMTP_USE_TLS = os.environ.get('SMTP_USE_TLS', 'true').lower() == 'true'
RESEND_API_KEY = os.environ.get("RESEND_API_KEY", "")
EMAIL_SENDER_NAME = os.environ.get("EMAIL_SENDER_NAME", "INSPECURE")
EMAIL_FROM = os.environ.get("EMAIL_FROM", "")

EMAIL_SENDER_NAME = os.environ.get('EMAIL_SENDER_NAME', 'PT SUCOFINDO (Persero)')
EMAIL_FROM = os.environ.get('EMAIL_FROM', SMTP_USER)
APP_PUBLIC_URL = os.environ.get('APP_PUBLIC_URL', '').strip().rstrip('/')

PASSWORD_RESET_URL_BASE = os.environ.get('PASSWORD_RESET_URL_BASE', '').strip().rstrip('/')


EMAIL_BCC_DEFAULT = [e.strip() for e in os.environ.get('EMAIL_BCC_DEFAULT', '').split(',') if e.strip()]

REKAP_HARI = int(os.environ.get('REKAP_HARI', 28))    
REKAP_JAM = int(os.environ.get('REKAP_JAM', 10))        
REKAP_MENIT = int(os.environ.get('REKAP_MENIT', 0))
REKAP_BULAN_KEDEPAN = int(os.environ.get('REKAP_BULAN_KEDEPAN', 3)) 


SCHEDULER_ENABLED = os.environ.get('SCHEDULER_ENABLED', 'true').lower() == 'true'


R2_ACCOUNT_ID = os.environ.get('R2_ACCOUNT_ID', '')
R2_ACCESS_KEY_ID = os.environ.get('R2_ACCESS_KEY_ID', '')
R2_SECRET_ACCESS_KEY = os.environ.get('R2_SECRET_ACCESS_KEY', '')
R2_BUCKET_NAME = os.environ.get('R2_BUCKET_NAME', '')
R2_ENDPOINT_URL = (
    f"https://{R2_ACCOUNT_ID}.r2.cloudflarestorage.com" if R2_ACCOUNT_ID else ''
)
# Presigned URL (link sementara buat lihat/download dokumen) berlaku berapa lama
R2_PRESIGNED_EXPIRY_SECONDS = int(os.environ.get('R2_PRESIGNED_EXPIRY_SECONDS', 3600))  # 1 jam

R2_ENABLED = bool(R2_ACCOUNT_ID and R2_ACCESS_KEY_ID and R2_SECRET_ACCESS_KEY and R2_BUCKET_NAME)


BACKUP_ENABLED = os.environ.get('BACKUP_ENABLED', 'true').lower() == 'true'
BACKUP_JAM = int(os.environ.get('BACKUP_JAM', 3))       
BACKUP_MENIT = int(os.environ.get('BACKUP_MENIT', 0))
BACKUP_RETENTION_DAYS = int(os.environ.get('BACKUP_RETENTION_DAYS', 30))  
