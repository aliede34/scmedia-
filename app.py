from app import create_app, socketio


app = create_app()


if __name__ == "__main__":
    # For local development; in production use eventlet/gevent for websockets
    socketio.run(app, debug=True)


