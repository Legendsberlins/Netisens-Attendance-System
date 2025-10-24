Place the site logo at the following path so the templates can load it using Django's static tag:

form/static/forms/netisens-logo-full.png (or .svg/.jpg)

Steps:
1. Create the directory if missing: form/static/forms/
2. Add your image named exactly: netisens-logo-full.png (or update base.html to match the filename).
 
 To use a JPG as the site logo and favicon (recommended if you have a JPG):

 - Place your JPG at: form/static/forms/netisens-logo.jpg
 - The templates already reference this file for the favicon and will prefer webp/svg/png for the page logo. If you want the page logo to specifically use the JPG, update `form/templates/forms/base.html` <picture> sources to include the JPG.

 Note: I added a placeholder SVG `netisens-logo-full.svg` so you should already see a logo. Replace with the real `netisens-logo.jpg` file to use a proper JPEG favicon and image.
3. In development, run `python manage.py runserver` and Django will serve static files automatically when DEBUG=True.
4. In production, ensure you collect static files and configure your static file server (e.g., WhiteNoise already added in settings).

If you'd like, I can add a sample placeholder SVG into the static folder so you have something to start with.