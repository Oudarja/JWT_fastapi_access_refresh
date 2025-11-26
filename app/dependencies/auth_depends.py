from fastapi.security import OAuth2PasswordBearer

# This defines how FastAPI extracts the JWT token from the request
# The "tokenUrl" matches login endpoint (the one that issues tokens)
# and the /login endpoint issues token
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")
