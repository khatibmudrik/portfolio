from getpass import getpass
from werkzeug.security import generate_password_hash

pw = getpass("Choose admin password: ")
print(generate_password_hash(pw))