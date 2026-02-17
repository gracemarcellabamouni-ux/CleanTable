# Python Flask Project

This project is a web application developed with the Flask framework in Python. It provides an interface for student management, authentication, and administrative features.

## Project Structure

- `run.py`: Entry point of the Flask application.
- `cleantab/`: Main package containing business logic, routes, models, and static files.
  - `models.py`: Defines data models (e.g., users, students, etc.).
  - `routes.py`: Contains the main application routes.
  - `static/`: Static files (CSS, JS, images).
  - `templates/`: HTML templates for page rendering.
    - `base.html`: Base template.
    - `register.html`: Registration page.
    - `auth/`: Authentication-related pages (login, etc.).
    - `admin/`: Administration pages (tables, forms, etc.).
- `instance/site.db`: Application SQLite database.

## Installation

1. **Clone the repository**
2. **Create a virtual environment**
   ```bash
   python -m venv venv
   .\venv\Scripts\activate
   ```
3. **Install dependencies**
   ```bash
   pip install flask flask_sqlalchemy flask_wtf flask_login
   ```
4. **Run the application**
   ```bash
   python run.py
   ```

## Main Features
- Authentication (login, registration)
- Student management
- Administration interface
- Data storage with SQLite

## Simplified Structure
```
run.py
cleantab/
  models.py
  routes.py
  static/
  templates/
instance/
  site.db
```

## Authors
- BALIMA Hector Giscard
- Pare Mibienpan Joseph
- BAMOUNI Grâce Marcella
- BASSINGA Keya
- BONKOUNGOU W Vanessa Mariatou

## License
This project is licensed under the MIT License.
Projet CleanTable — mis à jour par gracemarcellabamouni-ux
