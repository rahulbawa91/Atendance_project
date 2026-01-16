# Deployment Guide

This guide covers deploying the Django Attendance Management System to production.

## Prerequisites

- Python 3.8+
- PostgreSQL or MySQL (recommended for production)
- Web server (Nginx/Apache)
- WSGI server (Gunicorn/uWSGI)
- Domain name (optional)
- SSL certificate (recommended)

## Step 1: Server Setup

### Update System
```bash
sudo apt update && sudo apt upgrade -y
```

### Install Dependencies
```bash
sudo apt install python3-pip python3-venv nginx postgresql postgresql-contrib
```

## Step 2: Database Setup

### PostgreSQL
```bash
sudo -u postgres psql

CREATE DATABASE attendance_db;
CREATE USER attendance_user WITH PASSWORD 'your_secure_password';
ALTER ROLE attendance_user SET client_encoding TO 'utf8';
ALTER ROLE attendance_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE attendance_user SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE attendance_db TO attendance_user;
\q
```

## Step 3: Application Setup

### Clone/Upload Project
```bash
cd /var/www/
sudo mkdir attendance_system
sudo chown $USER:$USER attendance_system
cd attendance_system
# Upload your project files here
```

### Create Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate
```

### Install Dependencies
```bash
pip install -r requirements.txt
pip install gunicorn psycopg2-binary
```

### Configure Environment Variables
```bash
cp .env.example .env
nano .env
```

Update `.env`:
```env
SECRET_KEY=generate-a-strong-secret-key-here
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com,your-server-ip

DATABASE_ENGINE=django.db.backends.postgresql
DATABASE_NAME=attendance_db
DATABASE_USER=attendance_user
DATABASE_PASSWORD=your_secure_password
DATABASE_HOST=localhost
DATABASE_PORT=5432
```

### Update settings.py for Production
Add to `settings.py`:
```python
import os
from pathlib import Path

# Security Settings
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = 'DENY'

# Static and Media Files
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
MEDIA_ROOT = os.path.join(BASE_DIR, 'mediafiles')
```

### Run Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### Create Superuser
```bash
python manage.py createsuperuser
```

### Collect Static Files
```bash
python manage.py collectstatic --noinput
```

### Set Permissions
```bash
sudo chown -R www-data:www-data /var/www/attendance_system
sudo chmod -R 755 /var/www/attendance_system
```

## Step 4: Gunicorn Setup

### Create Gunicorn Service
```bash
sudo nano /etc/systemd/system/attendance.service
```

Add:
```ini
[Unit]
Description=Attendance Management System
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/attendance_system
Environment="PATH=/var/www/attendance_system/venv/bin"
ExecStart=/var/www/attendance_system/venv/bin/gunicorn \
          --workers 3 \
          --bind unix:/var/www/attendance_system/attendance.sock \
          attendance_system.wsgi:application

[Install]
WantedBy=multi-user.target
```

### Start Gunicorn
```bash
sudo systemctl start attendance
sudo systemctl enable attendance
sudo systemctl status attendance
```

## Step 5: Nginx Configuration

### Create Nginx Config
```bash
sudo nano /etc/nginx/sites-available/attendance
```

Add:
```nginx
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;

    location = /favicon.ico { access_log off; log_not_found off; }
    
    location /static/ {
        alias /var/www/attendance_system/staticfiles/;
    }
    
    location /media/ {
        alias /var/www/attendance_system/mediafiles/;
    }

    location / {
        include proxy_params;
        proxy_pass http://unix:/var/www/attendance_system/attendance.sock;
    }
}
```

### Enable Site
```bash
sudo ln -s /etc/nginx/sites-available/attendance /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

## Step 6: SSL Certificate (Let's Encrypt)

### Install Certbot
```bash
sudo apt install certbot python3-certbot-nginx
```

### Obtain Certificate
```bash
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com
```

### Auto-renewal
```bash
sudo certbot renew --dry-run
```

## Step 7: Firewall Configuration

```bash
sudo ufw allow 'Nginx Full'
sudo ufw allow OpenSSH
sudo ufw enable
```

## Step 8: Monitoring & Maintenance

### View Logs
```bash
# Application logs
sudo journalctl -u attendance -f

# Nginx logs
sudo tail -f /var/log/nginx/error.log
sudo tail -f /var/log/nginx/access.log
```

### Restart Services
```bash
sudo systemctl restart attendance
sudo systemctl restart nginx
```

### Database Backup
```bash
# Create backup script
sudo nano /usr/local/bin/backup_attendance.sh
```

Add:
```bash
#!/bin/bash
BACKUP_DIR="/backups/attendance"
DATE=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR
pg_dump -U attendance_user attendance_db > $BACKUP_DIR/backup_$DATE.sql
find $BACKUP_DIR -type f -mtime +7 -delete
```

Make executable:
```bash
sudo chmod +x /usr/local/bin/backup_attendance.sh
```

Add to crontab:
```bash
crontab -e
# Add: 0 2 * * * /usr/local/bin/backup_attendance.sh
```

## Updating the Application

```bash
cd /var/www/attendance_system
source venv/bin/activate
git pull  # or upload new files
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
sudo systemctl restart attendance
```

## Troubleshooting

### Check Service Status
```bash
sudo systemctl status attendance
sudo systemctl status nginx
```

### Check Logs
```bash
sudo journalctl -u attendance -n 50
```

### Permission Issues
```bash
sudo chown -R www-data:www-data /var/www/attendance_system
```

### Database Connection Issues
Check PostgreSQL is running:
```bash
sudo systemctl status postgresql
```

## Performance Optimization

### Enable Gzip Compression in Nginx
Add to nginx config:
```nginx
gzip on;
gzip_vary on;
gzip_types text/plain text/css application/json application/javascript text/xml application/xml;
```

### Database Optimization
```bash
# Vacuum database
sudo -u postgres psql attendance_db -c "VACUUM ANALYZE;"
```

### Caching (Optional)
Install Redis:
```bash
sudo apt install redis-server
pip install django-redis
```

Add to settings.py:
```python
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': 'redis://127.0.0.1:6379/1',
    }
}
```

## Security Checklist

- ✅ DEBUG = False in production
- ✅ Strong SECRET_KEY
- ✅ HTTPS enabled
- ✅ Firewall configured
- ✅ Regular backups
- ✅ Updated dependencies
- ✅ Secure database password
- ✅ Limited file permissions
- ✅ Monitor logs regularly
- ✅ Keep system updated

## Support

For issues or questions, refer to Django documentation or create an issue in the project repository.