from app.config import settings

def run():
    import uvicorn
    # Trust X-Forwarded-* only from the Nginx reverse proxy (FORWARDED_ALLOW_IPS),
    # so a client cannot spoof its address or the request scheme.
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        proxy_headers=True,
        forwarded_allow_ips=settings.FORWARDED_ALLOW_IPS,
        server_header=False
    )

if __name__ == "__main__":
    run()
