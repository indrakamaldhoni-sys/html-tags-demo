import json
import os
import re
import sqlite3
from datetime import date, datetime, timezone
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parent
DATABASE = ROOT / "restaurant.db"
PORT = int(os.environ.get("PORT", "8000"))
PUBLIC_FILES = {
    "/", "/index.html", "/food.html", "/desserts.html", "/drinks.html",
    "/booking.html", "/order.html", "/grievance.html", "/styles.css", "/script.js",
}

MENU = [
    {
        "name": "Whipped ricotta",
        "category": "food",
        "course": "Small plate",
        "description": "Grilled sourdough, local honey, cracked black pepper.",
        "price": 320,
        "image": "https://images.unsplash.com/photo-1485963631004-f2f00b1d6606?auto=format&fit=crop&w=760&q=80",
        "image_alt": "Fresh bread served with a creamy dip",
    },
    {
        "name": "Market tomato salad",
        "category": "food",
        "course": "Small plate",
        "description": "Heirloom tomatoes, basil, sherry vinegar, torn bread.",
        "price": 380,
        "image": "https://images.unsplash.com/photo-1512621776951-a57141f2eefd?auto=format&fit=crop&w=760&q=80",
        "image_alt": "A colorful seasonal salad with fresh vegetables",
    },
    {
        "name": "Crispy artichokes",
        "category": "food",
        "course": "Small plate",
        "description": "Lemon aioli, garden herbs, a little flaky salt.",
        "price": 350,
        "image": "https://images.unsplash.com/photo-1547592180-85f173990554?auto=format&fit=crop&w=760&q=80",
        "image_alt": "A fresh plate of vegetables and herbs",
    },
    {
        "name": "Sunday roast chicken",
        "category": "food",
        "course": "Main course",
        "description": "Half bird, crispy potatoes, lemon pan jus, greens.",
        "price": 690,
        "image": "https://images.unsplash.com/photo-1532550907401-a500c9a57435?auto=format&fit=crop&w=760&q=80",
        "image_alt": "Roasted chicken served with a bright green salad",
    },
    {
        "name": "Wild mushroom pasta",
        "category": "food",
        "course": "Main course",
        "description": "Hand-cut ribbons, parmesan, thyme, brown butter.",
        "price": 590,
        "image": "https://images.unsplash.com/photo-1473093295043-cdd812d0e601?auto=format&fit=crop&w=760&q=80",
        "image_alt": "Fresh pasta with mushrooms and herbs",
    },
    {
        "name": "Paneer tikka",
        "category": "food",
        "course": "Small plate",
        "description": "Tandoor-charred paneer, peppers, mint chutney.",
        "price": 320,
        "image": "https://images.unsplash.com/photo-1599487488170-d11ec9c172f0?auto=format&fit=crop&w=760&q=80",
        "image_alt": "Tandoor-grilled paneer with herbs",
    },
    {
        "name": "Dal makhani",
        "category": "food",
        "course": "Main course",
        "description": "Slow-simmered black lentils, cream, warm spices.",
        "price": 340,
        "image": "https://images.unsplash.com/photo-1546833999-b9f581a1996d?auto=format&fit=crop&w=760&q=80",
        "image_alt": "A bowl of rich Indian lentil curry",
    },
    {
        "name": "Chole bhature",
        "category": "food",
        "course": "Main course",
        "description": "Punjabi chickpea curry with fluffy fried bhature.",
        "price": 240,
        "image": "https://images.unsplash.com/photo-1603894584373-5ac82b2ae398?auto=format&fit=crop&w=760&q=80",
        "image_alt": "Indian curry served with bread",
    },
    {
        "name": "Butter chicken",
        "category": "food",
        "course": "Main course",
        "description": "Tandoori chicken, tomato makhani gravy, fresh cream.",
        "price": 420,
        "image": "https://images.unsplash.com/photo-1603894584373-5ac82b2ae398?auto=format&fit=crop&w=760&q=80",
        "image_alt": "Butter chicken curry garnished with herbs",
    },
    {
        "name": "Tandoori veg platter",
        "category": "food",
        "course": "Main course",
        "description": "Seasonal vegetables from the tandoor with house chutneys.",
        "price": 460,
        "image": "https://images.unsplash.com/photo-1547592180-85f173990554?auto=format&fit=crop&w=760&q=80",
        "image_alt": "A platter of grilled vegetables",
    },
    {
        "name": "Olive oil cake",
        "category": "desserts",
        "course": "Dessert",
        "description": "Citrus cream, macerated berries, sugared thyme.",
        "price": 280,
        "image": "https://images.unsplash.com/photo-1578985545062-69928b1d9587?auto=format&fit=crop&w=760&q=80",
        "image_alt": "A slice of beautifully decorated cake",
    },
    {
        "name": "Gulab jamun",
        "category": "desserts",
        "course": "Dessert",
        "description": "Soft milk dumplings, cardamom syrup, pistachio.",
        "price": 120,
        "image": "https://images.unsplash.com/photo-1631452180519-c014fe946bc7?auto=format&fit=crop&w=760&q=80",
        "image_alt": "Indian sweets served with syrup",
    },
    {
        "name": "Rasmalai",
        "category": "desserts",
        "course": "Dessert",
        "description": "Chilled saffron milk, soft paneer, toasted nuts.",
        "price": 160,
        "image": "https://images.unsplash.com/photo-1631452180519-c014fe946bc7?auto=format&fit=crop&w=760&q=80",
        "image_alt": "A traditional Indian dessert with nuts",
    },
    {
        "name": "Gajar halwa",
        "category": "desserts",
        "course": "Dessert",
        "description": "Warm carrot pudding, ghee, cashew, green cardamom.",
        "price": 150,
        "image": "https://images.unsplash.com/photo-1601050690597-df0568f70950?auto=format&fit=crop&w=760&q=80",
        "image_alt": "A warm Indian dessert topped with nuts",
    },
    {
        "name": "Chocolate brownie",
        "category": "desserts",
        "course": "Dessert",
        "description": "Fudgy dark chocolate, vanilla cream, sea salt.",
        "price": 190,
        "image": "https://images.unsplash.com/photo-1606313564200-e75d5e30476c?auto=format&fit=crop&w=760&q=80",
        "image_alt": "A rich chocolate brownie",
    },
    {
        "name": "Masala chai",
        "category": "drinks",
        "course": "Hot drink",
        "description": "House-brewed Assam tea, milk, warming spices.",
        "price": 70,
        "image": "https://images.unsplash.com/photo-1571934811356-5cc061b6821f?auto=format&fit=crop&w=760&q=80",
        "image_alt": "A cup of freshly brewed tea",
    },
    {
        "name": "Mango lassi",
        "category": "drinks",
        "course": "Cold drink",
        "description": "Ripe mango, chilled yogurt, a pinch of cardamom.",
        "price": 140,
        "image": "https://images.unsplash.com/photo-1546173159-315724a31696?auto=format&fit=crop&w=760&q=80",
        "image_alt": "A refreshing mango drink",
    },
    {
        "name": "Fresh lime soda",
        "category": "drinks",
        "course": "Cold drink",
        "description": "Fresh lime, sparkling soda, sweet or salted.",
        "price": 100,
        "image": "https://images.unsplash.com/photo-1600271886742-f049cd451bba?auto=format&fit=crop&w=760&q=80",
        "image_alt": "A glass of fresh citrus soda",
    },
    {
        "name": "Cold coffee",
        "category": "drinks",
        "course": "Cold drink",
        "description": "Slow-brewed coffee, chilled milk, a little sweetness.",
        "price": 160,
        "image": "https://images.unsplash.com/photo-1461023058943-07fcbe16d735?auto=format&fit=crop&w=760&q=80",
        "image_alt": "A glass of iced coffee",
    },
    {
        "name": "Ginger lemonade",
        "category": "drinks",
        "course": "Cold drink",
        "description": "Fresh lemon, ginger syrup, soda, mint.",
        "price": 120,
        "image": "https://images.unsplash.com/photo-1544145945-f90425340c7e?auto=format&fit=crop&w=760&q=80",
        "image_alt": "A chilled lemonade with citrus",
    },
]
MENU_BY_ID = {
    re.sub(r"[^a-z0-9]+", "-", item["name"].lower()).strip("-"): item
    for item in MENU
}

RESERVATION_TIMES = {
    "5:00 PM", "5:30 PM", "6:00 PM", "6:30 PM", "7:00 PM",
    "7:30 PM", "8:00 PM", "8:30 PM", "9:00 PM",
}
OCCASIONS = {"", "Birthday", "Anniversary", "Just because"}
GRIEVANCE_CATEGORIES = {
    "Complaint", "Service feedback", "Food feedback", "Suggestion", "Other",
}


def initialize_database():
    with sqlite3.connect(DATABASE) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS reservations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                date TEXT NOT NULL,
                time TEXT NOT NULL,
                guests INTEGER NOT NULL,
                occasion TEXT NOT NULL DEFAULT '',
                notes TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL,
                phone TEXT NOT NULL,
                email TEXT NOT NULL DEFAULT '',
                address TEXT NOT NULL,
                city TEXT NOT NULL,
                postal_code TEXT NOT NULL,
                landmark TEXT NOT NULL DEFAULT '',
                items_json TEXT NOT NULL,
                subtotal INTEGER NOT NULL,
                payment_method TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'requested',
                created_at TEXT NOT NULL
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS grievances (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                category TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )


def validate_reservation(payload):
    if not isinstance(payload, dict):
        raise ValueError("Please send a valid reservation.")

    text_fields = ("name", "email", "date", "time", "occasion", "notes")
    if any(not isinstance(payload.get(field, ""), str) for field in text_fields):
        raise ValueError("Please check the reservation details and try again.")
    name = payload.get("name", "").strip()
    email = payload.get("email", "").strip()
    reservation_date = payload.get("date", "")
    reservation_time = payload.get("time", "")
    occasion = payload.get("occasion", "")
    notes = payload.get("notes", "").strip()

    if not 2 <= len(name) <= 80:
        raise ValueError("Please enter a name between 2 and 80 characters.")
    if len(email) > 254 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise ValueError("Please enter a valid email address.")
    if isinstance(payload.get("guests"), bool):
        raise ValueError("Please choose between 1 and 8 guests.")
    try:
        parsed_date = date.fromisoformat(reservation_date)
    except (TypeError, ValueError):
        raise ValueError("Please choose a valid reservation date.") from None
    if parsed_date < date.today():
        raise ValueError("Please choose today or a future date.")
    if reservation_time not in RESERVATION_TIMES:
        raise ValueError("Please choose one of the available reservation times.")
    try:
        guests = int(payload.get("guests", 0))
    except (TypeError, ValueError):
        raise ValueError("Please choose between 1 and 8 guests.") from None
    if not 1 <= guests <= 8:
        raise ValueError("Please choose between 1 and 8 guests.")
    if occasion not in OCCASIONS:
        raise ValueError("Please choose a valid occasion.")
    if len(notes) > 500:
        raise ValueError("Please keep your note under 500 characters.")

    return {
        "name": name,
        "email": email,
        "date": parsed_date.isoformat(),
        "time": reservation_time,
        "guests": guests,
        "occasion": occasion,
        "notes": notes,
    }


def validate_grievance(payload):
    if not isinstance(payload, dict):
        raise ValueError("Please send a valid message.")

    name = payload.get("name")
    email = payload.get("email")
    category = payload.get("category")
    message = payload.get("message")
    if not all(isinstance(value, str) for value in (name, email, category, message)):
        raise ValueError("Please complete all the message details.")

    name = name.strip()
    email = email.strip()
    message = message.strip()
    if not 2 <= len(name) <= 80:
        raise ValueError("Please enter a name between 2 and 80 characters.")
    if len(email) > 254 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise ValueError("Please enter a valid email address.")
    if category not in GRIEVANCE_CATEGORIES:
        raise ValueError("Please choose a valid message topic.")
    if not 10 <= len(message) <= 2000:
        raise ValueError("Please enter a message between 10 and 2000 characters.")

    return {
        "name": name,
        "email": email,
        "category": category,
        "message": message,
    }


def validate_order(payload):
    if not isinstance(payload, dict):
        raise ValueError("Please send valid order details.")

    fields = ("name", "phone", "email", "address", "city", "postal_code", "landmark", "payment_method")
    if any(not isinstance(payload.get(field, ""), str) for field in fields):
        raise ValueError("Please check the delivery details and try again.")

    name = payload["name"].strip()
    phone = re.sub(r"[\s()-]", "", payload["phone"])
    if phone.startswith("+91"):
        phone = phone[3:]
    email = payload["email"].strip()
    address = payload["address"].strip()
    city = payload["city"].strip()
    postal_code = payload["postal_code"].strip()
    landmark = payload["landmark"].strip()

    if not 2 <= len(name) <= 80:
        raise ValueError("Please enter a name between 2 and 80 characters.")
    if not re.fullmatch(r"[6-9]\d{9}", phone):
        raise ValueError("Please enter a valid 10-digit Indian mobile number.")
    if email and (len(email) > 254 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email)):
        raise ValueError("Please enter a valid email address.")
    if not 8 <= len(address) <= 200:
        raise ValueError("Please enter a delivery address between 8 and 200 characters.")
    if not 2 <= len(city) <= 80:
        raise ValueError("Please enter your city or town.")
    if not re.fullmatch(r"\d{6}", postal_code):
        raise ValueError("Please enter a valid 6-digit PIN code.")
    if len(landmark) > 100:
        raise ValueError("Please keep the landmark under 100 characters.")
    if payload["payment_method"] != "cod":
        raise ValueError("Cash on delivery is the only payment option currently available.")

    submitted_items = payload.get("items")
    if not isinstance(submitted_items, list) or not 1 <= len(submitted_items) <= 20:
        raise ValueError("Your cart must contain between 1 and 20 different items.")

    quantities = {}
    for submitted_item in submitted_items:
        if not isinstance(submitted_item, dict):
            raise ValueError("Please check the items in your cart.")
        item_id = submitted_item.get("id")
        quantity = submitted_item.get("quantity")
        if not isinstance(item_id, str) or item_id not in MENU_BY_ID:
            raise ValueError("Your cart contains an item that is no longer available.")
        if isinstance(quantity, bool) or not isinstance(quantity, int) or not 1 <= quantity <= 10:
            raise ValueError("Each item quantity must be between 1 and 10.")
        quantities[item_id] = quantities.get(item_id, 0) + quantity
        if quantities[item_id] > 10:
            raise ValueError("You can order up to 10 of each item.")

    items = [
        {
            "id": item_id,
            "name": MENU_BY_ID[item_id]["name"],
            "quantity": quantity,
            "price": MENU_BY_ID[item_id]["price"],
        }
        for item_id, quantity in quantities.items()
    ]
    subtotal = sum(item["price"] * item["quantity"] for item in items)
    if not 1 <= sum(item["quantity"] for item in items) <= 50:
        raise ValueError("Please limit your order to 50 items.")

    return {
        "name": name,
        "phone": phone,
        "email": email,
        "address": address,
        "city": city,
        "postal_code": postal_code,
        "landmark": landmark,
        "items": items,
        "subtotal": subtotal,
        "payment_method": "cod",
    }


class RestaurantHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def send_json(self, status, value):
        body = json.dumps(value).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/api/menu":
            menu = [
                {
                    **item,
                    "id": re.sub(r"[^a-z0-9]+", "-", item["name"].lower()).strip("-"),
                }
                for item in MENU
            ]
            self.send_json(200, menu)
            return
        if path == "/api/health":
            self.send_json(200, {"status": "ok"})
            return
        if path.startswith("/api/"):
            self.send_json(404, {"error": "API endpoint not found."})
            return
        if path not in PUBLIC_FILES:
            self.send_json(404, {"error": "Page not found."})
            return
        super().do_GET()

    def do_POST(self):
        path = urlsplit(self.path).path
        if path not in {"/api/reservations", "/api/grievances", "/api/orders"}:
            self.send_json(404, {"error": "API endpoint not found."})
            return

        try:
            content_length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self.send_json(400, {"error": "Invalid request size."})
            return
        if content_length <= 0 or content_length > 16_384:
            self.send_json(413, {"error": "Please send a smaller request."})
            return
        if self.headers.get_content_type() != "application/json":
            self.send_json(415, {"error": "Requests must use JSON."})
            return

        try:
            payload = json.loads(self.rfile.read(content_length))
        except (json.JSONDecodeError, UnicodeDecodeError):
            self.send_json(400, {"error": "Please send a valid JSON request."})
            return

        if path == "/api/orders":
            try:
                order = validate_order(payload)
            except ValueError as error:
                self.send_json(400, {"error": str(error)})
                return

            with sqlite3.connect(DATABASE) as connection:
                cursor = connection.execute(
                    """
                    INSERT INTO orders
                        (customer_name, phone, email, address, city, postal_code,
                         landmark, items_json, subtotal, payment_method, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        order["name"],
                        order["phone"],
                        order["email"],
                        order["address"],
                        order["city"],
                        order["postal_code"],
                        order["landmark"],
                        json.dumps(order["items"]),
                        order["subtotal"],
                        order["payment_method"],
                        datetime.now(timezone.utc).isoformat(),
                    ),
                )
                order_id = cursor.lastrowid

            self.send_json(201, {
                "message": "Order request received.",
                "order_id": order_id,
                "subtotal": order["subtotal"],
                "item_count": sum(item["quantity"] for item in order["items"]),
            })
            return

        if path == "/api/reservations":
            try:
                reservation = validate_reservation(payload)
            except ValueError as error:
                self.send_json(400, {"error": str(error)})
                return

            with sqlite3.connect(DATABASE) as connection:
                connection.execute(
                    """
                    INSERT INTO reservations
                        (name, email, date, time, guests, occasion, notes, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        reservation["name"],
                        reservation["email"],
                        reservation["date"],
                        reservation["time"],
                        reservation["guests"],
                        reservation["occasion"],
                        reservation["notes"],
                        datetime.now(timezone.utc).isoformat(),
                    ),
                )

            self.send_json(201, {
                "message": "Reservation request received.",
                "name": reservation["name"],
                "date": reservation["date"],
                "time": reservation["time"],
                "guests": reservation["guests"],
            })
            return

        try:
            grievance = validate_grievance(payload)
        except ValueError as error:
            self.send_json(400, {"error": str(error)})
            return

        with sqlite3.connect(DATABASE) as connection:
            connection.execute(
                """
                INSERT INTO grievances (name, email, category, message, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    grievance["name"],
                    grievance["email"],
                    grievance["category"],
                    grievance["message"],
                    datetime.now(timezone.utc).isoformat(),
                ),
            )

        self.send_json(201, {
            "message": "Feedback received.",
            "name": grievance["name"],
            "category": grievance["category"],
        })


if __name__ == "__main__":
    initialize_database()
    server = ThreadingHTTPServer(("127.0.0.1", PORT), RestaurantHandler)
    print(f"Saffron & Stone is running at http://127.0.0.1:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down restaurant server.")
        server.server_close()
