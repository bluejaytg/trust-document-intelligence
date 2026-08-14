from mangum import Mangum

from services.api.app.main import app

handler = Mangum(app, lifespan="off")
