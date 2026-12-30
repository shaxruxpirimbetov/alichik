python cdb.py || exit 1
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
