import os
from app.config import settings

def run():
    import uvicorn
    # Trust proxy headers so request.client and HTTPS scheme work behind Nginx
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        proxy_headers=True,
        forwarded_allow_ips="*"
    )

if __name__ == "__main__":
    run()
