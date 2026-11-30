import os

from app import create_app

app = create_app()

if __name__ == '__main__':
    host = os.environ.get('FLASK_RUN_HOST', '0.0.0.0')
    port = int(os.environ.get('FLASK_RUN_PORT', '8085'))
    debug = os.environ.get('FLASK_DEBUG', '').strip().lower() in ('1', 'true', 'yes')
    print(f"Starting AECC RADIUS System on http://{host}:{port} (debug={debug})")
    app.run(host=host, port=port, debug=debug)
