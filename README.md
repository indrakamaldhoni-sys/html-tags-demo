# Saffron & Stone

A responsive restaurant website with a small Python web server, JSON APIs, an INR-priced menu, and SQLite-backed reservation requests. It uses only Python's standard library; the menu and reservation form work when served through the app.

## Run locally

1. Install Python 3.9 or newer.
2. From this folder, run:

   ```powershell
   python app.py
   ```

3. Open [http://127.0.0.1:8000](http://127.0.0.1:8000).

Set the `PORT` environment variable to use a different port. The SQLite database is created as `restaurant.db` the first time the server starts.

The site has separate pages for the home page, food menu, desserts, drinks, table booking, online order checkout, and feedback/grievances. The category links, order buttons, and booking buttons navigate to their own pages.

## API

- `GET /api/menu` — returns the current INR-priced menu, grouped into `food`, `desserts`, and `drinks`.
- `GET /api/health` — returns the server health status.
- `POST /api/reservations` — validates a reservation request and saves it to SQLite. Send JSON fields `name`, `email`, `date` (`YYYY-MM-DD`), `time`, and `guests`; `occasion` and `notes` are optional.
- `POST /api/grievances` — validates feedback or a complaint and stores it in SQLite. Send JSON fields `name`, `email`, `category`, and `message`.
- `POST /api/orders` — validates a cart and delivery details, calculates prices from the server menu, and stores the order in SQLite. Cash on delivery is currently supported; the restaurant confirms delivery availability and any delivery fee by phone.

The site uses externally hosted Unsplash images and Google Fonts. The homepage reviews are marked as samples; replace them with verified customer feedback before publishing. Update the sample menu, hours, and restaurant name to match your business before publishing. Reservation, order, and grievance submissions are stored locally; the app does not send emails or accept online payments automatically.
