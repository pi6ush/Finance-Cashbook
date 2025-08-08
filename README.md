# Finance Project

A Django-based finance management application for tracking income, expenses, categories, and analyzing financial data. The project includes features for uploading and processing Excel files, visualizing monthly trends, and generating subject-wise summaries.

## Features

- **User Authentication**: Only authorized finance users can access the dashboard and manage data.
- **Dashboard**: Visualizes income, expenses, and balance trends by month.
- **Transaction Management**: Add, view, and list transactions with receipt uploads and category validation.
- **Category Management**: Create and view categories, with real-time fund tracking.
- **Itemized Expenses**: Detailed expense breakdown.
- **Transaction Logbook**: Chronological log of all transactions.
- **Excel Upload & Analysis**:
  - Upload Excel files to calculate column totals and find mismatches.
  - Generate subject-wise summaries from uploaded Excel data.
  - Download subject summary as an Excel file.

## Setup Instructions

1. **Clone the repository**
    ```bash
    git clone <your-repo-url>
    cd financeproject
    ```

2. **Create and activate a virtual environment**
    ```bash
    python -m venv venv
    venv\Scripts\activate  # On Windows
    ```

3. **Install dependencies**
    ```bash
    pip install -r requirements.txt
    ```

4. **Apply migrations**
    ```bash
    python manage.py migrate
    ```

5. **Create a superuser**
    ```bash
    python manage.py createsuperuser
    ```

6. **Run the development server**
    ```bash
    python manage.py runserver
    ```

7. **Access the application**
    - Visit [http://localhost:8000/](http://localhost:8000/) in your browser.

## Usage

- Log in with your finance user credentials.
- Use the dashboard to monitor financial trends.
- Add transactions and categories as needed.
- Upload Excel files for analysis via the provided interface.

## File Structure

- `financeapp/views.py` — Main business logic and view functions.
- `financeapp/models.py` — Data models for categories and transactions.
- `financeapp/forms.py` — Django forms for user input.
- `financeapp/templates/financeapp/` — HTML templates for the UI.

## Dependencies

- Django
- pandas
- openpyxl
- xlrd

(See `requirements.txt` for the full list.)

## Notes

- Make sure your user model includes the `is_finance_user` attribute for access control.
- Uploaded files are stored temporarily; configure your storage settings as needed.



