import asyncio

from orchestra import create_app


app = create_app()


if __name__ == "__main__":
    asyncio.get_event_loop().run_until_complete(app.async_startup())
    app.run(host="127.0.0.1", port=5000, debug=False, use_reloader=False)
