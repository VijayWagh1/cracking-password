import hashlib
import json
import os
import secrets
import sys
from getpass import getpass
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse

DB_FILE = "password_hash_data.json"
WEB_HOST = "localhost"
WEB_PORT = 8000


def generate_salt(length: int = 16) -> str:
    return secrets.token_hex(length)


def hash_password(password: str, salt: str) -> str:
    digest = hashlib.sha256((salt + password).encode("utf-8")).hexdigest()
    return digest


def load_hash_data() -> dict:
    if not os.path.exists(DB_FILE):
        return {}
    with open(DB_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_hash_data(data: dict) -> None:
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def create_password_hash() -> None:
    password = getpass("Enter a plain text password to hash: ")
    if not password:
        print("No password entered. Aborting.")
        return

    salt = generate_salt()
    password_hash = hash_password(password, salt)
    data = {"salt": salt, "hash": password_hash, "plain_text": password}
    save_hash_data(data)

    print("Password has been hashed and saved.")
    print("Stored hash:", password_hash)
    print("Plain text password stored for lookup.")


def verify_password() -> None:
    data = load_hash_data()
    if not data:
        print("No password hash is stored yet. Create one first.")
        return

    password = getpass("Enter a plain text password to verify: ")
    if not password:
        print("No password entered. Aborting.")
        return

    expected_hash = hash_password(password, data["salt"])
    if secrets.compare_digest(expected_hash, data["hash"]):
        print("Password is correct. The entered password matches the stored hash.")
    else:
        print("Password is incorrect. The entered password does not match the stored hash.")


def lookup_password_by_hash() -> None:
    data = load_hash_data()
    if not data:
        print("No password hash is stored yet. Create one first.")
        return

    password_hash = input("Enter the hash password to look up: ").strip()
    if not password_hash:
        print("No hash entered. Aborting.")
        return

    if password_hash == data.get("hash"):
        plain_text = data.get("plain_text", "Not found")
        print(f"✓ Hash found! Plain text password: {plain_text}")
    else:
        print("✗ Hash not found in database.")


def show_menu() -> None:
    print("\nPassword Hashing Demo")
    print("1) Create and save password hash")
    print("2) Verify a plain text password against stored hash")
    print("3) Look up plain text password by hash")
    print("4) Show stored hash info")
    print("5) Run local web interface")
    print("6) Quit")


def show_stored_hash_info() -> None:
    data = load_hash_data()
    if not data:
        print("No password hash is stored yet.")
        return

    print("Stored hash data:")
    print(json.dumps(data, indent=2))


def html_page(title: str, body: str) -> str:
    return f"""<!DOCTYPE html>
<html lang=\"en\">
<head>
  <meta charset=\"UTF-8\">
  <title>{title}</title>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 2rem; }}
    input[type=text], input[type=password] {{ width: 100%; padding: 0.5rem; margin: 0.5rem 0; }}
    input[type=submit] {{ padding: 0.5rem 1rem; }}
    .message {{ background: #f4f4f4; padding: 1rem; border: 1px solid #ddd; margin-bottom: 1rem; }}
  </style>
</head>
<body>
  <h1>{title}</h1>
  {body}
</body>
</html>"""


def build_menu_page(message: str = "") -> str:
    content = ""
    if message:
        content += f"<div class=\"message\">{message}</div>"
    content += (
        "<p>Use the links below to create a password hash, verify a password, or decode a hash to get the plain text.</p>"
        "<ul>"
        "<li><a href=\"/create\">Create password hash</a></li>"
        "<li><a href=\"/verify\">Verify password</a></li>"
        "<li><a href=\"/lookup\">Decode hash → Get plain text</a></li>"
        "<li><a href=\"/info\">Stored hash info</a></li>"
        "</ul>"
    )
    return html_page("Password Hashing Demo", content)


def create_page(message: str = "") -> str:
    content = ""
    if message:
        content += f"<div class=\"message\">{message}</div>"
    content += (
        "<form method=\"POST\" action=\"/create\">"
        "<label>Enter a plain text password:</label>"
        "<input type=\"password\" name=\"password\" required>"
        "<input type=\"submit\" value=\"Hash password\">"
        "</form>"
        "<p><a href=\"/\">Back to menu</a></p>"
    )
    return html_page("Create Password Hash", content)


def verify_page(message: str = "") -> str:
    content = ""
    if message:
        content += f"<div class=\"message\">{message}</div>"
    content += (
        "<form method=\"POST\" action=\"/verify\">"
        "<label>Enter a plain text password to verify:</label>"
        "<input type=\"password\" name=\"password\" required>"
        "<input type=\"submit\" value=\"Verify password\">"
        "</form>"
        "<p><a href=\"/\">Back to menu</a></p>"
    )
    return html_page("Verify Password", content)


def lookup_page(message: str = "") -> str:
    content = ""
    if message:
        content += f"<div class=\"message\">{message}</div>"
    content += (
        "<form method=\"POST\" action=\"/lookup\">"
        "<label>Paste hash password to get plain text:</label>"
        "<input type=\"text\" name=\"hash\" required placeholder=\"Paste your hash here...\" size=\"80\">"
        "<input type=\"submit\" value=\"Decode hash\">"
        "</form>"
        "<p><a href=\"/\">Back to menu</a></p>"
    )
    return html_page("Lookup Password by Hash", content)


def info_page() -> str:
    data = load_hash_data()
    if not data:
        return html_page("Stored Hash Info", "<p>No password hash is stored yet.</p><p><a href=\"/\">Back to menu</a></p>")

    info = json.dumps(data, indent=2)
    return html_page("Stored Hash Info", f"<pre>{info}</pre><p><a href=\"/\">Back to menu</a></p>")


def start_web_ui() -> None:
    class PasswordHTTPRequestHandler(BaseHTTPRequestHandler):
        def send_html(self, html: str, status: int = 200) -> None:
            encoded = html.encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(encoded)))
            self.end_headers()
            self.wfile.write(encoded)

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            if parsed.path == "/":
                self.send_html(build_menu_page())
            elif parsed.path == "/create":
                self.send_html(create_page())
            elif parsed.path == "/verify":
                self.send_html(verify_page())
            elif parsed.path == "/lookup":
                self.send_html(lookup_page())
            elif parsed.path == "/info":
                self.send_html(info_page())
            else:
                self.send_html(html_page("Not Found", "<p>Page not found.</p><p><a href=\"/\">Back to menu</a></p>"), 404)

        def do_POST(self) -> None:
            parsed = urlparse(self.path)
            length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(length).decode("utf-8")
            form = parse_qs(body)
            password = form.get("password", [""])[0]
            hash_input = form.get("hash", [""])[0]

            if parsed.path == "/create":
                if not password:
                    self.send_html(create_page("No password entered. Please try again."))
                    return
                salt = generate_salt()
                password_hash = hash_password(password, salt)
                save_hash_data({"salt": salt, "hash": password_hash, "plain_text": password})
                message = (
                    "Password has been hashed and saved. "
                    "Plain text password stored for lookup."
                )
                self.send_html(create_page(message))
            elif parsed.path == "/verify":
                data = load_hash_data()
                if not data:
                    self.send_html(verify_page("No password hash is stored yet. Create one first."))
                    return
                expected_hash = hash_password(password, data["salt"])
                if secrets.compare_digest(expected_hash, data["hash"]):
                    self.send_html(verify_page("✓ Password is correct. It matches the stored hash."))
                else:
                    self.send_html(verify_page("✗ Password is incorrect. It does not match the stored hash."))
            elif parsed.path == "/lookup":
                data = load_hash_data()
                if not data:
                    self.send_html(lookup_page("No password hash is stored yet. Create one first."))
                    return
                if not hash_input:
                    self.send_html(lookup_page("No hash entered. Please try again."))
                    return
                if hash_input == data.get("hash"):
                    plain_text = data.get("plain_text", "Not found")
                    self.send_html(lookup_page(f"✓ Hash found! Plain text password: <strong>{plain_text}</strong>"))
                else:
                    self.send_html(lookup_page("✗ Hash not found in database."))
            else:
                self.send_html(html_page("Not Found", "<p>Page not found.</p><p><a href=\"/\">Back to menu</a></p>"), 404)

        def log_message(self, format: str, *args) -> None:
            return

    server_address = (WEB_HOST, WEB_PORT)
    try:
        with ThreadingHTTPServer(server_address, PasswordHTTPRequestHandler) as httpd:
            print(f"\n✓ Server started successfully!")
            print(f"✓ Open your browser and go to: http://{WEB_HOST}:{WEB_PORT}/")
            print(f"✓ Press Ctrl+C to stop the server.\n")
            httpd.serve_forever()
    except OSError as e:
        if e.errno == 48 or e.errno == 98:  # Address already in use
            print(f"\n✗ Error: Port {WEB_PORT} is already in use.")
            print(f"✗ Try closing other applications or wait a moment.\n")
        else:
            print(f"\n✗ Error: {e}\n")
        sys.exit(1)





def main() -> None:
    import sys
    
    # If argument is "web", start web UI directly
    if len(sys.argv) > 1 and sys.argv[1] == "web":
        start_web_ui()
        return
    
    while True:
        show_menu()
        choice = input("Choose an option: ").strip()
        if choice == "1":
            create_password_hash()
        elif choice == "2":
            verify_password()
        elif choice == "3":
            lookup_password_by_hash()
        elif choice == "4":
            show_stored_hash_info()
        elif choice == "5":
            start_web_ui()
        elif choice == "6":
            print("Goodbye.")
            sys.exit(0)
        else:
            print("Invalid option. Enter 1, 2, 3, 4, 5, or 6.")


if __name__ == "__main__":
    main()
