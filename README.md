# TimeTableGenerate

A Django-based timetable management and generation system for schools, colleges, and coaching institutes. The project helps administrators manage subjects, teachers, divisions, teacher availability, and subject-teacher assignments before generating conflict-aware class timetables.

## Features

- Dashboard with quick stats for teachers, subjects, divisions, and recent timetable runs
- Subject management with weekly hour requirements and display colors
- Teacher management with subject associations
- Division management for grades/classes
- Division-wise subject and teacher assignment
- Configurable timetable generation by working days and periods per day
- Teacher availability constraints for unavailable periods
- Conflict checks to prevent:
  - one teacher being scheduled in multiple places at the same time
  - one division receiving multiple classes in the same period
  - classes being scheduled during marked teacher unavailable hours
- Saved generation runs with success and failure status
- Timetable result views grouped by division

## Tech Stack

- Python
- Django 6+
- SQLite
- HTML templates
- CSS
- JavaScript

## Project Structure

```text
TimeTableGenerate/
|-- manage.py
|-- requirements.txt
|-- db.sqlite3
|-- scheduler/
|   |-- models.py
|   |-- forms.py
|   |-- views.py
|   |-- urls.py
|   |-- generator.py
|   `-- migrations/
|-- timetable_project/
|   |-- settings.py
|   |-- urls.py
|   |-- asgi.py
|   `-- wsgi.py
|-- templates/
|   |-- base.html
|   `-- scheduler/
`-- static/
    |-- css/
    |-- js/
    `-- favicon.ico
```

## Getting Started

### Prerequisites

- Python 3.12 or newer
- pip
- virtualenv recommended

### Installation

1. Clone the repository:

```bash
git clone <repository-url>
cd TimeTableGenerate
```

2. Create and activate a virtual environment:

```bash
python -m venv .venv
```

On Windows:

```bash
.venv\Scripts\activate
```

On macOS/Linux:

```bash
source .venv/bin/activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Apply database migrations:

```bash
python manage.py migrate
```

5. Create an admin user, if needed:

```bash
python manage.py createsuperuser
```

6. Start the development server:

```bash
python manage.py runserver
```

7. Open the app in your browser:

```text
http://127.0.0.1:8000/
```

## Usage

1. Add subjects with subject name, code, weekly hours, and color.
2. Add teachers and assign the subjects they can teach.
3. Add divisions such as `Grade 10 - A`.
4. Assign subjects and teachers to each division.
5. Go to the Generate Timetable page.
6. Choose working days and periods per day.
7. Mark teacher unavailable periods, if required.
8. Generate the timetable and review the division-wise result.

## Timetable Generation Logic

The generator creates timetable entries from configured division-subject-teacher assignments. It attempts to place each required class period into an available day and period slot while checking teacher conflicts, division conflicts, and teacher unavailable hours.

Slots are selected with a simple distribution strategy so classes are spread across available days instead of being packed into the earliest day.

## Main Routes

| Route | Description |
| --- | --- |
| `/` | Dashboard |
| `/subjects/` | Manage subjects |
| `/teachers/` | Manage teachers |
| `/divisions/` | Manage divisions |
| `/divisions/<id>/subjects/` | Assign subjects and teachers to a division |
| `/generate/` | Generate a timetable |
| `/timetables/` | View saved timetable runs |
| `/admin/` | Django admin |

## Development Notes

- The default database is SQLite (`db.sqlite3`).
- Static assets are stored in `static/`.
- HTML templates are stored in `templates/`.
- Timetable generation logic lives in `scheduler/generator.py`.
- The app currently uses Django development settings. Configure `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, static files, and database settings before production deployment.

## Testing

Run the Django test suite with:

```bash
python manage.py test
```

## License

Add your project license here.
