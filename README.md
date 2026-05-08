**Chama Management System**

A modern web-based Chama Management System designed to simplify group savings, contributions, loan management, member administration, and financial tracking. The system provides secure and efficient management of chama activities through an easy-to-use dashboard.

---

## Features

### Member Management

* Register and manage chama members
* View member profiles and contribution history
* Assign member roles and permissions

### Contributions & Savings

* Record member contributions
* Track savings progress
* Generate contribution reports
* Automatic balance calculations

### Loan Management

* Apply for loans
* Loan approval workflow
* Repayment tracking
* Interest calculation support

### Admin Dashboard

* View system analytics
* Monitor contributions and loans
* Manage members and transactions
* Financial overview and reporting

### Notifications

* SMS notifications integration
* Contribution reminders
* Loan repayment alerts

### Security

* Secure authentication system
* Password protection
* Role-based access control

---

## Tech Stack

### Frontend

* HTML5
* CSS3
* JavaScript
* Bootstrap / Jinja Templates

### Backend

* Python
* Flask Framework

### Database

* SQLite (Development)
* Compatible with MySQL/PostgreSQL

### Other Technologies

* SMS API Integration
* RESTful Routing
* Flask ORM Models

---

## Project Structure

```bash
chama-management-system/
│
├── app.py
├── models.py
├── sms_service.py
├── instance/
│   └── chama.db
│
├── templates/
│   ├── admin_dashboard.html
│   ├── member_dashboard.html
│   ├── login.html
│   └── ...
│
├── static/
│   ├── css/
│   ├── js/
│   └── images/
│
├── requirements.txt
└── README.md
```

---

## Installation Guide

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/chama-management-system.git
cd chama-management-system
```

### 2. Create a Virtual Environment

#### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

#### Linux / macOS

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Application

```bash
python app.py
```

### 5. Open in Browser

```bash
http://127.0.0.1:5000
```

---

## Default System Modules

| Module         | Description                      |
| -------------- | -------------------------------- |
| Authentication | Login and access control         |
| Contributions  | Member savings tracking          |
| Loans          | Loan applications and repayments |
| Reports        | Financial summaries              |
| Notifications  | SMS alerts and reminders         |
| Dashboard      | Admin and member insights        |

---

## Future Improvements

* Mobile App Integration
* STK Push (M-Pesa) Integration
* AI-based financial insights
* Automated report generation
* Multi-chama support
* Cloud deployment support

---

## Screenshots

* Login page
* Admin dashboard
* Member dashboard
* Loan management page

Example:

```markdown
![Dashboard Screenshot](screenshots/dashboard.png)
```

---

## Contributing

Contributions are welcome.

To contribute:

1. Fork the project
2. Create a feature branch

```bash
git checkout -b feature-name
```

3. Commit changes

```bash
git commit -m "Added new feature"
```

4. Push to branch

```bash
git push origin feature-name
```

5. Open a Pull Request

---

## License

This project is licensed under the MIT License.

---

## Author

**Mark Nyaribo Buruchara**
IT Student | Software Developer | AI Enthusiast

---

## Contact

* Email: [mark10972004@gmail.com](mailto:mark10972004@gmail.com)
* GitHub: [https://github.Buruchara1](https://github.com/Buruchara1)

---

## Support the Project

If you like this project, give it a ⭐ on GitHub.
